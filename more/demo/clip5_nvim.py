"""Clip 5 (Neovim + files): Lazy update, explorer, Ctrl+P files into buffers, grep, yazi image preview and rename."""
import os, subprocess, time
import rec

D = rec.FAKE_HOME / "dotfiles"


def setup(home):
    rec.stowed_home(home)
    # own copy of the plugins (APFS clone, instant), so the Lazy update never touches the real ones
    (rec.DATA / "nvim").unlink()
    subprocess.run(["cp", "-cR", str(rec.REAL_HOME / ".local/share/nvim"), str(rec.DATA / "nvim")], check=True)


def leader(k, label=None, hold=2.4):
    t.key(" ", label, hold) if label else t.send(" ")
    time.sleep(0.15)
    t.send(k)


def find_file(name, label=None):
    t.key("\x10", label, hold=2.6) if label else t.send("\x10")   # Ctrl+P: find files
    t.wait_quiet(0.5)
    t.type(name, cps=12)
    time.sleep(0.7)
    t.enter(0.2)
    t.wait_quiet(0.5)
    time.sleep(0.6)


t = rec.Take("demo-nvim", home_setup=setup, cwd=D)
t.wait_quiet(1.0)
t.send("clear\r")
t.wait_quiet(0.6)
t.start()
time.sleep(0.8)

t.type("nvim")
t.enter()
t.wait_quiet(0.8)
time.sleep(0.8)

# plugin manager: update everything
t.key("l", "l|Lazy plugin manager", hold=1.8)
t.wait_quiet(0.6)
time.sleep(0.6)
t.key("U", "U|update all plugins", hold=2.4)
a = t.now()
with t.fast(3):
    time.sleep(1.5)
    t.wait_quiet(3.0, timeout=180)              # includes treesitter rebuilding parsers
t.marks.append((a + 2.4, t.now() - a - 2.4, "|3x while plugins update"))
time.sleep(1.8)
for _ in range(4):                               # q only closes Lazy once it's idle
    t.send("q")
    time.sleep(0.8)
    if "Update (U)" not in t.text():
        break
t.wait_quiet(0.5)
# restart after updating, like you would: a fresh nvim with the new plugins
t.type(":qa")
t.enter(0.3)
t.wait_quiet(0.8)
t.type("nvim")
t.enter()
t.wait_quiet(1.2)
time.sleep(0.6)

# file explorer
leader("e", "Space+e|file explorer", hold=2.6)
t.wait_for(r"Explorer", timeout=10)
t.wait_quiet(0.6)
for k in "jjjjjjjjjj":
    t.send(k)
    time.sleep(0.2)
t.send("l")                                      # expand tmux/
time.sleep(0.6)
t.send("j")
time.sleep(0.3)
t.send("l")                                      # expand .config/
time.sleep(1.4)
leader("e")                                      # close it again
time.sleep(0.6)

# find files: each one opens in a new buffer
find_file("readme", "Ctrl+P|find a file, open it")
find_file("brewfile")
find_file("check.sh")
t.key("H", "Shift+H|previous buffer", hold=1.6)
time.sleep(1.0)
t.send("H")
time.sleep(1.0)
t.key("L", "Shift+L|next buffer", hold=1.6)
time.sleep(1.2)
leader("f")
t.key("b", "Space+f+b|pick from open buffers", hold=2.6)
t.wait_quiet(0.5)
time.sleep(1.6)
t.send("\x1b")
time.sleep(0.6)

# grep the project
leader("/", "Space+/|grep the whole project", hold=2.8)
t.wait_quiet(0.5)
t.type("vim-tmux", cps=10)
t.wait_quiet(0.6)
time.sleep(1.4)
t.enter(0.2)
t.wait_quiet(0.6)
time.sleep(1.6)
t.type(":qa")
t.enter(0.3)
t.wait_quiet(0.5)
time.sleep(0.6)

# yazi: image preview and rename
t.mark("|yazi: file manager with previews", hold=2.6)
t.type("yazi")
t.enter()
t.wait_quiet(0.8)
time.sleep(0.6)
t.type("/assets", cps=8)
t.enter(0.3)
time.sleep(0.5)
t.send("\x1b")
time.sleep(0.3)
t.send("l")                                      # into assets/: image previews render
t.mark("|images render in the preview", hold=2.6)
time.sleep(2.6)
t.send("j")
time.sleep(2.0)
t.key("r", "r|rename", hold=2.6)
time.sleep(0.8)
t.send("\x15")                                   # clear the name, keep the extension
time.sleep(0.4)
t.type("nvim-dashboard", cps=12)
time.sleep(0.5)
t.enter(0.2)
time.sleep(2.2)
screen = t.text()
t.send("q")
t.wait_quiet(0.5)
time.sleep(1.0)
t.finish()
if os.environ.get("DRY"):
    print(screen)
