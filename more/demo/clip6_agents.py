"""Clip 6 (agents): herdr with several projects and agents, Claude Code doing a real task, a side job, lazygit to review."""
import json, os, re, subprocess, time
import rec

D = rec.FAKE_HOME / "dotfiles"
PREFIX = "\x02"
TASK = "add a kgs alias for kubectl get svc to zsh/.zshrc, next to the other kubectl aliases"


PROJECTS = {
    "api": {"main.go": 'package main\n\nimport "net/http"\n\nfunc main() {\n\thttp.ListenAndServe(":8080", nil)\n}\n',
            "go.mod": "module example.com/api\n\ngo 1.23\n"},
    "web": {"package.json": '{\n  "name": "web",\n  "private": true,\n  "scripts": { "dev": "vite" }\n}\n',
            "src/App.tsx": "export default function App() {\n  return <h1>hello</h1>\n}\n"},
}
API_TASK = "add a GET /health handler to main.go that returns 200 and ok"


def herdr(*args):
    env = {**rec.sandbox_env(), "SHELL": "/bin/zsh"}
    r = subprocess.run(["herdr", *args], env=env, capture_output=True, text=True)
    return r.stdout.strip()


def status(pane):
    """herdr's own view of the agent in `pane`: idle, working, blocked, done or unknown."""
    for a in json.loads(herdr("agent", "list") or "{}").get("result", {}).get("agents", []):
        if a["pane_id"] == pane:
            return a["agent_status"]
    return None


def wait_status(pane, wanted, timeout=180):
    end = time.time() + timeout
    while time.time() < end:
        if status(pane) in wanted:
            return
        time.sleep(0.3)
    raise TimeoutError(f"{pane} never reached {wanted}")


def start_claude(pane):
    """claude in an existing pane; answers the one-time folder trust question."""
    herdr("pane", "run", pane, "claude")
    answered = False                             # answer once: a second Enter can land on "No, exit"
    for _ in range(90):
        screen = herdr("pane", "read", pane, "--source", "visible", "--lines", "40")
        if "trust this folder" in screen and not answered:
            answered = True
            herdr("agent", "send-keys", pane, "down")
            time.sleep(0.3)
            herdr("agent", "send-keys", pane, "enter")
        elif "accept edits on" in screen:
            return
        time.sleep(0.5)
    raise TimeoutError(f"claude never became ready in {pane}")


def setup(home):
    rec.stowed_home(home)
    rec.claude_home(home)
    env = rec.sandbox_env()
    for name, files in PROJECTS.items():
        p = home / "projects" / name
        for rel, text in files.items():
            (p / rel).parent.mkdir(parents=True, exist_ok=True)
            (p / rel).write_text(text)
        for cmd in (["git", "init", "-q", "-b", "main"], ["git", "add", "."], ["git", "commit", "-qm", "init"]):
            subprocess.run(cmd, cwd=p, env=env, check=True)
    # off camera: a running herdr with every project open and an agent in each, dotfiles still a plain shell
    subprocess.Popen(["herdr", "server"], env={**env, "SHELL": "/bin/zsh"},
                     stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    time.sleep(2)
    herdr("workspace", "create", "--cwd", str(home / "dotfiles"))
    for name in PROJECTS:
        created = json.loads(herdr("workspace", "create", "--cwd", str(home / "projects" / name)))
        start_claude(created["result"]["root_pane"]["pane_id"])
    herdr("workspace", "focus", "w1")


t = rec.Take("demo-agents", home_setup=setup, cwd=D)
t.wait_quiet(1.0)
t.send("clear\r")
t.wait_quiet(0.5)
t.start()
time.sleep(0.8)

herdr("agent", "prompt", "w2:p1", API_TASK)          # the api agent gets busy while we watch
t.mark("|herdr: every project and its agents in one sidebar", hold=3.0)
t.type("herdr")
t.enter()
t.wait_quiet(1.2)
time.sleep(0.6)

t.type("claude")
t.enter()
t.wait_for(r"accept edits on", timeout=40)
t.wait_quiet(0.8)
time.sleep(0.8)

t.type(TASK, cps=24)
time.sleep(0.5)
t.enter(0.2)
wait_status("w1:p1", {"working", "blocked"}, timeout=60)
t.mark("|Claude Code works in its pane; the sidebar shows its status", hold=3.0)
time.sleep(2.2)

# side job while the agent works
t.key(PREFIX, "Ctrl+B+-|split: run something else meanwhile", hold=2.6)
time.sleep(0.15)
t.send("-")
t.wait_quiet(0.8)
t.type("glo")
t.enter()
t.wait_quiet(0.5)
time.sleep(1.6)
t.send("q")                                      # leave the pager; the graph stays on screen
time.sleep(0.6)

# Claude Code always asks before editing a shell rc file: wait for it, hop back, approve
a = t.now()
with t.fast(4):
    wait_status("w1:p1", {"blocked"})
t.marks.append((a, t.now() - a, "|4x while Claude works"))
t.mark("|the agent asks before touching .zshrc", hold=2.4)
time.sleep(2.4)
t.key("\x0b", "Ctrl+K|back to the agent's pane", hold=1.6)
time.sleep(1.2)
t.key("\r", "Enter|approve the edit", hold=1.8)
time.sleep(0.6)

# fast-forward until the agent is idle again
a = t.now()
with t.fast(4):
    time.sleep(1.0)
    wait_status("w1:p1", {"done", "idle"}, timeout=240)
    time.sleep(1.0)
t.marks.append((a, t.now() - a, "|4x while Claude works"))
t.mark("|done: the status dot changes", hold=2.6)
time.sleep(2.6)

t.key(PREFIX, "Ctrl+B+b|collapse the sidebar for more room", hold=2.2)
time.sleep(0.15)
t.send("b")
t.wait_quiet(0.5)
time.sleep(1.4)
t.key(PREFIX, "Ctrl+B+g|lazygit popup: review what the agent changed", hold=3.2)
time.sleep(0.15)
t.send("g")
t.wait_quiet(0.8)
t.send("j")                                      # cursor onto the modified file so the diff shows
time.sleep(3.2)
screen = t.text()
t.send("q")
t.wait_quiet(0.5)
time.sleep(1.4)
t.finish()
herdr("server", "stop")
if os.environ.get("DRY"):
    print(screen)
