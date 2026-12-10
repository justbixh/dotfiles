"""Clip 7 (fzf): Ctrl+P finds files anywhere (Ctrl+\\ cycles the preview), Ctrl+O here, Alt+C, Ctrl+T, nvim **<Tab>, kill **<Tab>."""
import os, subprocess, time
import rec

D = rec.FAKE_HOME / "dotfiles"
def setup(home):
    rec.stowed_home(home)
    # exact matching for ** completion: a fuzzy "http" matches half of all command lines, and the
    # process list must never show other apps' arguments
    with open(home / ".zshenv", "a") as f:
        f.write('export FZF_COMPLETION_OPTS="--exact"\n')


t = rec.Take("demo-fzf", home_setup=setup, cwd=D)
# off camera: something for kill ** to find
server = subprocess.Popen(["python3", "-m", "http.server", "9137", "--bind", "127.0.0.1"], cwd=rec.SANDBOX,
                          stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
t.wait_quiet(1.0)
t.send("clear\r")
t.wait_quiet(0.6)
t.start()
time.sleep(1.0)

# Ctrl+P: search $HOME, /etc, /opt, /usr/local; the pick opens in nvim
t.key("\x10", "Ctrl+P|find a file anywhere, open it in nvim", hold=2.8)
t.wait_quiet(0.8)
t.type("starship.toml", cps=9)
t.wait_quiet(0.6)
time.sleep(1.2)
t.key("\x1c", "Ctrl+\\|preview below, hidden, back", hold=3.6)   # Ctrl+\ cycles the preview window
time.sleep(1.1)
t.send("\x1c")
time.sleep(1.1)
t.send("\x1c")
time.sleep(1.2)
t.enter(0.2)
t.wait_quiet(0.8)
time.sleep(1.4)
t.type(":q")
t.enter(0.3)
t.wait_quiet(0.6)
time.sleep(0.6)

# Ctrl+O: search this folder; the pick opens in nvim
t.key("\x0f", "Ctrl+O|find a file here, open it in nvim", hold=2.8)
t.wait_quiet(0.8)
t.type("brewfile", cps=9)
t.wait_quiet(0.6)
time.sleep(1.4)
t.enter(0.2)
t.wait_quiet(0.8)
time.sleep(1.2)
t.type(":q")
t.enter(0.3)
t.wait_quiet(0.6)
time.sleep(0.6)

# Alt+C: jump into a folder, eza tree preview
t.key("\x1bc", "Alt+C|jump into a folder", hold=2.6)
t.wait_quiet(0.8)
t.type("nvim/lua", cps=9)
t.wait_quiet(0.6)
time.sleep(1.6)
t.enter(0.2)
t.wait_quiet(0.6)
time.sleep(1.0)

# Ctrl+T: drop a picked path into the command being typed
t.type("bat -r :12 ")
t.key("\x14", "Ctrl+T|insert a file path", hold=2.6)
t.wait_quiet(0.8)
t.type("navigator", cps=9)
t.wait_quiet(0.6)
time.sleep(1.4)
t.enter(0.2)
time.sleep(0.8)
t.enter(0.3)
t.wait_quiet(0.6)
time.sleep(1.8)

# ** completion: fzf right inside any command
t.type("nvim **")
t.key("\t", "**+Tab|fuzzy-complete inside any command", hold=2.8)
t.wait_quiet(0.6)
t.type("keymaps", cps=9)
t.wait_quiet(0.5)
time.sleep(1.2)
t.enter(0.2)                                     # puts the path on the command line
time.sleep(0.6)
t.enter(0.3)                                     # runs nvim
t.wait_quiet(0.8)
time.sleep(1.2)
t.type(":q")
t.enter(0.3)
t.wait_quiet(0.5)
time.sleep(0.6)

# kill **: pick a process; the query keeps the list to the throwaway server
t.type("kill -9 http.server**")
t.key("\t", "kill+**+Tab|pick a process to kill", hold=2.8)
t.wait_quiet(0.6)
time.sleep(1.6)
t.enter(0.2)
time.sleep(0.6)
t.enter(0.3)
t.wait_quiet(0.5)
time.sleep(2.0)
screen = t.text()
t.send("q")
t.wait_quiet(0.5)
time.sleep(0.6)
t.finish()
if os.environ.get("DRY"):
    print(screen)
