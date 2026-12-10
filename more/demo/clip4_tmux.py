"""Clip 4 (tmux): split + tree, pane hopping, floating scratch, lazygit popup, Alt+n windows, sessionx."""
import os, subprocess, time
import rec

D = rec.FAKE_HOME / "dotfiles"
PREFIX = "\x02"


def setup(home):
    rec.stowed_home(home)
    env = rec.sandbox_env()
    subprocess.run(["git", "switch", "-q", "-c", "feature/zsh-aliases"], cwd=D, env=env, check=True)
    with open(D / "zsh/.zshrc", "a") as f:
        f.write("alias ktop='kubectl top pod'\n")


t = rec.Take("demo-tmux", home_setup=setup, cwd=D)
t.wait_quiet(1.0)
# off camera: a working session with nvim in window 1, btop in window 2, and a second session
t.send("tmux new -s dotfiles -n nvim\r")
for _ in range(100):
    try:
        rec.tmux("has-session", "-t", "dotfiles")
        break
    except RuntimeError:
        time.sleep(0.1)
time.sleep(1.5)                                   # shell inside tmux is ready
rec.tmux("send-keys", "-t", "dotfiles:1", "nvim zsh/.zshrc", "Enter")
time.sleep(2.0)
rec.tmux("send-keys", "-t", "dotfiles:1", "G")
rec.tmux("new-window", "-d", "-t", "dotfiles:2", "-n", "btop", "-c", str(D), "btop")
rec.tmux("new-session", "-d", "-s", "notes", "-c", str(rec.FAKE_HOME))
time.sleep(1.0)
t.start()
time.sleep(1.2)

t.key(PREFIX, "Ctrl+B+v|split pane", hold=2.0)
time.sleep(0.15)
t.send("v")
t.wait_quiet(0.8)
time.sleep(0.4)
t.type("ltree 3 nvim/.config/nvim")
t.enter()
t.wait_quiet(0.6)
time.sleep(2.0)

t.key("\x08", "Ctrl+H|hop between nvim and tmux panes", hold=2.6)
time.sleep(1.1)
t.send("\x0c")
time.sleep(1.4)

t.key(PREFIX, "Ctrl+B+`|floating scratch shell: hide it, it keeps running", hold=2.6)
time.sleep(0.15)
t.send("`")
t.wait_quiet(0.8)
t.type("python3 -m http.server 8000")
t.enter()
t.wait_quiet(0.8)
time.sleep(1.8)
t.send(PREFIX)
time.sleep(0.15)
t.send("`")
t.wait_quiet(0.5)
time.sleep(0.6)

t.key(PREFIX, "Ctrl+B+g|lazygit popup: stage and commit", hold=3.0)
time.sleep(0.15)
t.send("g")
t.wait_quiet(0.8)
time.sleep(1.0)
t.send(" ")
time.sleep(0.9)
t.send("c")
time.sleep(0.8)
t.type("feat(zsh): add ktop alias for kubectl top")
time.sleep(0.5)
t.enter(0.2)
t.wait_quiet(0.6)
time.sleep(1.4)
t.send("q")
t.wait_quiet(0.6)
time.sleep(0.8)

t.key("\x1b2", "Alt+2|jump to window 2: btop", hold=3.0)
time.sleep(3.4)
t.key("\x1b1", "Alt+1|back to window 1")
time.sleep(1.4)

t.key(PREFIX, "Ctrl+B+s|sessionx: switch sessions", hold=3.0)
time.sleep(0.15)
t.send("s")
t.wait_quiet(0.8)
time.sleep(2.6)
screen = t.text()
t.send("\x1b")
time.sleep(1.2)
t.finish()
rec.tmux("kill-server")
if os.environ.get("DRY"):
    print(screen)
