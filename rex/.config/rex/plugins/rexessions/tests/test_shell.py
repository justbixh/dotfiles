import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]

# Mock only Rex and the interactive chooser; use real Bash, jq, and preview code.
FAKE_REX = r'''#!/usr/bin/env python3
import json, os, sys
args = sys.argv[1:]
with open(os.environ["TEST_LOG"], "a") as f:
    f.write(json.dumps(args) + "\n")
while args and args[0].startswith("-"):
    if args[0] in ("-S", "-C"):
        args = args[2:]
    else:
        args = args[1:]
case = os.environ.get("TEST_CASE", "")
sessions = [
    {"session_id": "session:source", "label": "Source"},
    {"session_id": "session:target", "label": "Same name"},
    {"session_id": "session:duplicate", "label": "Same name"},
    {"session_id": "session:odd", "label": "O'Brien $(touch SHOULD_NOT_EXIST) 雪\tline\nend\x1b[31m"},
]
if args[0] == "whoami":
    print(json.dumps({"endpoint": "unix:///tmp/test%20rex.sock"}))
elif args[0] == "ls":
    if case == "list-error":
        sys.exit("server unavailable")
    print(json.dumps({"sessions": sessions}))
elif args[:2] == ["session", "inspect"]:
    sid = args[2]
    if case == "stale" and sid == "session:target":
        sys.exit("session no longer exists")
    source = sid == "session:source"
    blocks = [
        {"block_id": "block:source" if source else "block:target", "creator_name": "com.superlogical.terminal"},
        {"block_id": "block:popup", "creator_name": "com.superlogical.terminal"},
    ]
    if case == "nonterminal":
        blocks = [{"block_id": "block:document", "creator_name": "other"}]
    focused = "block:popup" if source else ("block:document" if case == "fallback" else "block:target")
    print(json.dumps({
        "session_id": sid, "label": next(s["label"] for s in sessions if s["session_id"] == sid),
        "active_window_id": "window:active",
        "windows": [
            {"window_id": "window:inactive", "focused_block_id": "block:wrong", "layers": []},
            {"window_id": "window:active", "focused_block_id": focused, "layers": [{"blocks": blocks}]},
        ],
    }))
elif args[0] == "capture":
    if case == "capture-error":
        sys.exit("terminal closed")
    print("\n".join("history-line-%03d" % n for n in range(500)))
elif args[0] == "focus":
    pass
elif args[:2] == ["do", "session.select"]:
    if case == "denied":
        sys.exit("Turn on Remote Control")
else:
    sys.exit("unexpected rex call: " + repr(args))
'''

FAKE_FZF = r'''#!/usr/bin/env python3
import json, os, shlex, subprocess, sys
rows = sys.stdin.read().splitlines()
with open(os.environ["TEST_FZF"], "w") as f:
    json.dump({"rows": rows, "args": sys.argv[1:],
               "defaults": os.environ.get("FZF_DEFAULT_OPTS"),
               "file": os.environ.get("FZF_DEFAULT_OPTS_FILE")}, f)
case = os.environ.get("TEST_CASE", "")
if case == "cancel": sys.exit(130)
if case == "nomatch": sys.exit(1)
if case == "fzf-error": sys.exit(2)
if case == "invalid":
    print("session:forged\tForged")
    sys.exit(0)
wanted = os.environ.get("TEST_CHOICE", "session:target")
row = next(row for row in rows if row.split("\t", 1)[0] == wanted)
# Exercise the quoted preview command through the same shell fzf uses.
command = next(a.split("=", 1)[1] for a in sys.argv[1:] if a.startswith("--preview="))
command = command.replace("{1}", shlex.quote(wanted))
result = subprocess.run(["/bin/bash", "-c", command], capture_output=True, text=True)
with open(os.environ["TEST_PREVIEW"], "w") as f:
    f.write(result.stdout + result.stderr)
print(row)
'''


class ShellTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory(prefix="rexessions 'test ")
        self.dir = Path(self.tmp.name)
        self.bin = self.dir / "bin"
        self.bin.mkdir()
        for name, content in (("rex", FAKE_REX), ("fzf", FAKE_FZF)):
            path = self.bin / name
            path.write_text(content)
            path.chmod(0o755)
        shutil.copytree(ROOT / "scripts", self.dir / "scripts")
        self.env = dict(os.environ, PATH=str(self.bin) + os.pathsep + os.environ["PATH"],
                        REX_BIN_DIR=str(self.bin), REX_BLOCK="block:popup",
                        REX_SERVER="unwanted-remote", REX_CLIENT="unwanted-client",
                        FZF_DEFAULT_OPTS="--tmux --multi --print-query",
                        FZF_DEFAULT_OPTS_FILE="/does/not/exist",
                        TEST_LOG=str(self.dir / "calls"), TEST_FZF=str(self.dir / "fzf.json"),
                        TEST_PREVIEW=str(self.dir / "preview"))
        self.addCleanup(self.tmp.cleanup)

    def run_picker(self, case="", choice="session:target"):
        self.env.update(TEST_CASE=case, TEST_CHOICE=choice)
        return subprocess.run(
            ["/bin/bash", str(self.dir / "scripts/picker.sh"),
             "client:original", "session:source", "block:source", "55"],
            env=self.env, stdin=subprocess.DEVNULL, capture_output=True, text=True, timeout=10)

    def calls(self):
        return [json.loads(line) for line in (self.dir / "calls").read_text().splitlines()]

    def switched(self):
        return [a for a in self.calls() if "session.select" in a]

    def test_switch_and_preview(self):
        result = self.run_picker()
        self.assertEqual(result.returncode, 0, result.stderr)
        switch = self.switched()[0]
        self.assertIn("client:original", switch)
        self.assertIn("session_id=session:target", switch)
        self.assertIn("unix:///tmp/test%20rex.sock", switch)
        self.assertEqual(self.calls()[-1][-4:], ["focus", "-s", "session:source", "block:source"])
        captures = [c for c in self.calls() if "capture" in c]
        self.assertIn("block:target", captures[0])
        preview = (self.dir / "preview").read_text()
        self.assertNotIn("history-line-299", preview)
        self.assertIn("history-line-499", preview)
        fzf = json.loads((self.dir / "fzf.json").read_text())
        self.assertEqual(fzf["defaults"], "")
        self.assertEqual(fzf["file"], "")
        self.assertEqual(len(fzf["rows"]), 4)
        self.assertTrue(any("Source (current)" in row for row in fzf["rows"]))

    def test_duplicate_names_switch_by_id(self):
        self.assertEqual(self.run_picker(choice="session:duplicate").returncode, 0)
        self.assertIn("session_id=session:duplicate", self.switched()[0])

    def test_labels_are_data_and_paths_are_quoted(self):
        result = self.run_picker(choice="session:odd")
        self.assertEqual(result.returncode, 0, result.stderr)
        rows = json.loads((self.dir / "fzf.json").read_text())["rows"]
        self.assertIn("O'Brien $(touch SHOULD_NOT_EXIST) 雪 line end [31m", "\n".join(rows))
        self.assertFalse((ROOT / "SHOULD_NOT_EXIST").exists())
        self.assertIn("session_id=session:odd", self.switched()[0])

    def test_current_session_previews_original_not_picker(self):
        self.assertEqual(self.run_picker(choice="session:source").returncode, 0)
        capture = next(c for c in self.calls() if "capture" in c)
        self.assertIn("block:source", capture)
        self.assertNotIn("block:popup", capture)

    def test_nonterminal_has_explanation(self):
        self.assertEqual(self.run_picker(case="nonterminal").returncode, 0)
        self.assertIn("No terminal", (self.dir / "preview").read_text())
        self.assertFalse(any("capture" in c for c in self.calls()))

    def test_nonterminal_focus_falls_back_to_a_terminal(self):
        self.assertEqual(self.run_picker(case="fallback").returncode, 0)
        capture = next(c for c in self.calls() if "capture" in c)
        self.assertIn("block:target", capture)

    def test_capture_failure_stays_in_preview(self):
        self.assertEqual(self.run_picker(case="capture-error").returncode, 0)
        self.assertIn("Preview unavailable", (self.dir / "preview").read_text())

    def test_cancel_and_no_match_never_switch(self):
        for case in ("cancel", "nomatch"):
            with self.subTest(case=case):
                result = self.run_picker(case=case)
                self.assertEqual(result.returncode, 0, result.stderr)
                self.assertEqual(self.switched(), [])
                self.assertIn("focus", self.calls()[-1])

    def test_failures_are_visible_and_restore_focus(self):
        for case, message in (("list-error", "server unavailable"),
                              ("stale", "no longer exists"),
                              ("fzf-error", "fzf exited"),
                              ("invalid", "not a session ID"),
                              ("denied", "Remote Control")):
            with self.subTest(case=case):
                (self.dir / "calls").write_text("")
                result = self.run_picker(case=case)
                self.assertEqual(result.returncode, 1)
                self.assertIn(message, result.stderr)
                self.assertIn("focus", self.calls()[-1])
                self.assertEqual(len(self.switched()), 1 if case == "denied" else 0)


if __name__ == "__main__":
    unittest.main()
