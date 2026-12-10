"""Clip 2 (shell): syntax highlighting, autosuggestion, atuin, zoxide, vi-mode."""
import os, subprocess, time
import rec

D = rec.FAKE_HOME / "dotfiles"
HISTORY = [
    "brew bundle --file=macos/Brewfile",
    "bash more/check.sh",
    "stow --restow fzf nvim starship tmux yazi wezterm git zsh claude herdr",
    "nvim ~/.config/tmux/tmux.conf",
    "tmux source-file ~/.config/tmux/tmux.conf",
    "gsw -c feature/statusline",
    "lazygit",
    "glot -n 8",
    "gs",
    "herdr",
    "btop",
    "gpr",
]


def setup(home):
    rec.stowed_home(home)
    rec.seed_history(HISTORY, dirs=[D, D / "nvim/.config/nvim", D / "tmux/.config/tmux", D / "zsh/.config/zsh"])


t = rec.Take("demo-shell", home_setup=setup, cwd=D)
t.wait_quiet(1.0)
t.send("clear\r")
t.wait_quiet(0.6)
t.start()
time.sleep(1.0)

# syntax highlighting: red until it's a real command
t.mark("|syntax highlighting", hold=2.4)
t.type("lazygi", cps=9)
time.sleep(0.7)
t.type("t", cps=9)
time.sleep(1.0)
t.send("\x15")                                   # Ctrl+U clears the line
time.sleep(0.6)

# autosuggestion from history
t.type("glo", cps=9)
time.sleep(1.0)
t.key("\x05", "Ctrl+E|accept suggestion")
t.enter(0.6)
t.wait_quiet(0.6)
time.sleep(1.6)

# atuin
t.key("\x12", "Ctrl+R|atuin history", hold=2.6)
time.sleep(1.2)
t.type("check", cps=9)
time.sleep(1.4)
t.enter(0.2)
t.wait_quiet(0.6)
time.sleep(1.6)

# zoxide + cl (cd and list)
t.mark("|zoxide: jump by name")
t.type("z nv")
t.enter()
t.wait_quiet(0.5)
time.sleep(0.6)
t.type("cl lua")
t.enter()
t.wait_quiet(0.5)
time.sleep(1.8)

# zsh-vi-mode: fix the port without the arrow keys (tiny server on 8080, started off camera)
www = rec.SANDBOX / "www"
www.mkdir()
(www / "health").write_text('{"status":"ok"}\n')
server = subprocess.Popen(["python3", "-m", "http.server", "8080", "--bind", "127.0.0.1"], cwd=www,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
t.type("curl -s localhost:3000/health")
time.sleep(0.6)
t.key("\x1b", "Esc|vi mode")
time.sleep(0.8)
t.key("3", "3+b+c+w|back three words, change word", hold=2.6)
time.sleep(0.3)
t.send("b")
time.sleep(0.5)
t.send("c")
time.sleep(0.2)
t.send("w")
time.sleep(0.4)
t.type("8080", cps=10)
t.enter(0.6)
t.wait_quiet(0.5)
time.sleep(2.4)
server.kill()
screen = t.text()
t.finish()
if os.environ.get("DRY"):
    print(screen)
