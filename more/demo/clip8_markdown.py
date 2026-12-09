"""Clip 8 (markdown): edit in Neovim on the left, glow renders it on the right, then glow picks a file from the repo."""
import os, time
import rec

NOTES = rec.FAKE_HOME / "notes"
PREFIX = "\x02"
IDEAS = """# Dotfiles notes

Things this setup gives you on **every machine**.

## Daily keys

| Key | What it does |
|-----|--------------|
| `Ctrl+O` | find a file, open it in nvim |
| `Ctrl+R` | search history with atuin |
| `prefix + g` | lazygit popup |

> Edit in Neovim on the left, preview with glow on the right.
"""
NEW = ["", "## Next up", "", "- [x] record the demo clips", "- [ ] add them to the README", "- [ ] **push** it"]


def setup(home):
    rec.stowed_home(home)
    NOTES.mkdir()
    (NOTES / "ideas.md").write_text(IDEAS)


t = rec.Take("demo-markdown", home_setup=setup, cwd=NOTES)
t.wait_quiet(1.0)
# off camera: tmux with nvim on the left, a shell on the right
t.send("tmux new -s notes -n notes\r")
for _ in range(150):
    try:
        rec.tmux("has-session", "-t", "notes")
        break
    except RuntimeError:
        time.sleep(0.1)
time.sleep(1.5)
rec.tmux("send-keys", "-t", "notes:1", "nvim ideas.md", "Enter")
time.sleep(1.5)
rec.tmux("send-keys", "-t", "notes:1", "G")
rec.tmux("split-window", "-h", "-t", "notes:1", "-c", str(NOTES))
time.sleep(1.2)
rec.tmux("send-keys", "-t", "notes:1.2", "clear", "Enter")
time.sleep(0.8)
t.start()
time.sleep(1.2)

t.mark("|glow renders markdown in the terminal", hold=2.8)
t.type("glow -w 50 ideas.md")
t.enter()
t.wait_quiet(0.6)
time.sleep(2.0)

t.key("\x08", "Ctrl+H|over to Neovim, add a section", hold=2.6)
time.sleep(0.8)
for i, line in enumerate(NEW):
    t.send("o")                                  # new line below, insert mode
    time.sleep(0.1)
    t.type(line, cps=22)
    t.send("\x1b")
    time.sleep(0.15)
time.sleep(0.5)
t.type(":w")
t.key("\r", ":w|save", hold=1.6)
time.sleep(1.0)

t.key("\x0c", "Ctrl+L|back to the preview", hold=1.8)
time.sleep(0.8)
t.key("\x1b[A", "↑+Enter|render again", hold=2.6)
time.sleep(0.6)
t.enter(0.2)
t.wait_quiet(0.6)
time.sleep(2.6)

# zoom the preview pane so the README gets the full window
t.key(PREFIX, "Ctrl+B+z|zoom the pane to full window", hold=2.2)
time.sleep(0.15)
t.send("z")
t.wait_quiet(0.5)
time.sleep(1.0)

# glow's own picker: find a markdown file in the repo, open it
t.mark("|glow on a folder: find a markdown file, open it", hold=3.0)
t.type("glow ~/dotfiles")
t.enter()
t.wait_quiet(0.8)
time.sleep(0.8)
t.send("/")
time.sleep(0.4)
t.type("readme", cps=9)
time.sleep(0.8)
t.enter(0.2)                                     # accept the filter
time.sleep(0.6)
t.enter(0.2)                                     # open the file
t.wait_quiet(0.6)
time.sleep(1.4)
for _ in range(2):
    t.send("d")                                  # half-page down
    time.sleep(1.0)
time.sleep(0.8)
screen = t.text()
t.send("q")
t.wait_quiet(0.5)
time.sleep(0.6)
t.finish()
rec.tmux("kill-server")
if os.environ.get("DRY"):
    print(screen)
