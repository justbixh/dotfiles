"""Clip 1 (hero): clone, stow into a fresh $HOME, exec zsh, open nvim. Real speed."""
import os, shutil, subprocess, time
import rec


def setup(home):
    # like a real machine: these dirs exist before stowing (see rec.stowed_home)
    for d in [".claude", ".config/herdr"]:
        (home / d).mkdir(parents=True, exist_ok=True)


t = rec.Take("demo-hero", home_setup=setup)
t.start()
time.sleep(1.2)

t.type("git clone https://github.com/justbixh/dotfiles.git")
t.enter()
time.sleep(1)
while subprocess.run(["pgrep", "-f", "git clone https://github.com/justbixh"], capture_output=True).returncode == 0:
    time.sleep(0.2)
t.wait_quiet(0.6)

# off camera: plugin checkouts are gitignored, copy them so exec zsh doesn't download on screen
repo = rec.FAKE_HOME / "dotfiles"
for rel in ["zsh/.config/zsh/plugins", "tmux/.config/tmux/plugins"]:
    shutil.copytree(rec.REAL_HOME / ".config" / rel.split("/.config/")[1], repo / rel, symlinks=True)

time.sleep(0.8)
t.type("cd dotfiles && stow fzf nvim starship tmux yazi wezterm git zsh claude herdr")
t.enter()
t.wait_quiet(0.8)

time.sleep(1.4)
t.type("exec zsh -l")
t.enter()
t.wait_quiet(1.0)

time.sleep(1.6)
t.type("nvim")
t.enter()
t.wait_quiet(1.2)
time.sleep(3.0)
screen = t.text()
t.finish()
print("NVIM-ERRORS:", [l.strip() for l in screen.splitlines() if any(w in l.lower() for w in ("error", "mason", "jdtls", "failed"))])
