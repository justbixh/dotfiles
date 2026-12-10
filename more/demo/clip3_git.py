"""Clip 3 (git + fzf): branch and file changes show in the starship prompt, Ctrl+O opens a file in nvim."""
import os, time
import rec

D = rec.FAKE_HOME / "dotfiles"
t = rec.Take("demo-git", home_setup=rec.stowed_home, cwd=D)
t.wait_quiet(1.0)
t.send("clear\r")
t.wait_quiet(0.6)
t.start()
time.sleep(1.0)

t.type("gsw -c feature/zsh-aliases")
t.enter()
t.wait_quiet(0.4)
t.mark("|new branch shows in the prompt", hold=2.2)
time.sleep(2.0)

t.type('echo "alias ktop=\'kubectl top pod\'" >> zsh/.zshrc')
t.enter()
t.wait_quiet(0.4)
t.mark("|modified file: prompt icon", hold=2.2)
time.sleep(2.0)

t.type("touch notes.md")
t.enter()
t.wait_quiet(0.4)
t.mark("|untracked file: prompt icon", hold=2.2)
time.sleep(2.2)

t.key("\x0f", "Ctrl+O|find a file, open it in nvim", hold=2.4)
t.wait_quiet(0.5)
time.sleep(0.6)
t.type("zshrc", cps=8)
time.sleep(1.8)
t.enter(0.2)
t.wait_quiet(0.8)
time.sleep(1.0)
t.key("G", "G|jump to the end: gitsigns marks the new line", hold=2.8)
t.wait_quiet(0.5)
time.sleep(2.8)
screen = t.text()
t.type(":q")
t.enter(0.3)
t.wait_quiet(0.5)
time.sleep(1.4)
t.finish()
if os.environ.get("DRY"):
    print(screen)
