## Features

   - Supports scratch shell popups, lazygit popups for quick commits without leaving current screen, Better session switcher, session persistence so sessions survive machine restarts, ssh split support, and much more 
   - Multiple themes are present. Uncomment to use one and, reload config (Prefix R) to apply
   - Uses the machine clipboard instead of tmux internal keyboard. :If shared keyboard not working, verify by checking Remote/SSH (headless VMs): confirm Neovim picked its OSC 52 provider (automatic over SSH; check with `:checkhealth provider`) so yank reaches the local clipboard through nested tmux/SSH.


## Keybindings

   - Prefix is `C-b` (unchanged from default).
   - `prefix + c` → SSH-aware new window
   - `prefix + v` → split vertically (SSH-aware split)
   - `prefix + -` → split horizontally (SSH-aware split)
   - `prefix + h/j/k/l` → move between panes (also Ctrl+h/j/k/l works, including across Neovim splits)
   - `prefix + H/J/K/L` → swap panes
   - `prefix + r` → resize mode (h/j/k/l resize, Esc exits)
   - `prefix + Space` → cycle layouts 
   - `prefix + R` → reload config in place
   - `prefix + s` → sessionx fzf session switcher
   - `prefix + \`` → scratch popop with (requires floax. supports without pligin with less features)
   - `prefix + g` → lazygit popup (requires `lazygit` installed separately)
   - `Alt+b` → toggle glow markdown browser popup (requires `glow` installed separately)

   Remote working-directory preservation requires an OSC 7 prompt or a `PS1` the plugin can parse.


## SSH splits

SSH-aware splits re-run the pane's `ssh` command, so each split logs in again as the ssh user (a `su` inside the session is not carried over). To reuse one connection per host so splits don't ask for the password again, add to `~/.ssh/config`:

```sshconfig
# Reuse one connection per host, so splits don't ask for the password again
Host *
    ControlMaster auto
    ControlPath ~/.ssh/cm-%C
    ControlPersist 10m
    ServerAliveInterval 15
    ServerAliveCountMax 3
```

Then run `ssh <host>` once; splits after that reuse the connection (check with `ssh -O check <host>`).

If a split freezes on connect, the shared connection went stale (e.g. after WSL sleep or a network change): `pkill -f '\[mux\]'; rm -f ~/.ssh/cm-*`. The `ServerAlive*` lines make a dead connection get dropped automatically.

Or skip passwords entirely with a key: `ssh-copy-id etopup@myhost.example.com`.

Optional, on the VM only: silence the "Last login" message shown on every split's login.

```bash
touch ~/.hushlogin
```


## Dependencies not covered by Stow

These aren't dotfiles-managed and need manual install per machine:

| Tool | Used for | Install |
|---|---|---|
| `tpm` + plugins | plugin manager | step 3–4 above |
| `lazygit` | `prefix + g` popup | `brew install lazygit` / `dnf`/`apt` per distro, or gh release binary |
| `glow` | `Alt+b` popup | `brew install glow` / `dnf`/`apt` per distro, or gh release binary |
| `fzf` | sessionx picker backend | see `fzf/` stow package |


## New machine setup

If you are manually setting up only tmux, follow these steps. 

1. **Requires tmux** (>= 3.2 for `set-clipboard`, `allow-passthrough`)
   ```bash
   # macOS
   brew install tmux
   # Ubuntu/Debian
   sudo apt install tmux
   # RHEL/Oracle Linux
   sudo dnf install tmux
   ```

2. **Stow this package**
   ```bash
   cd ~/dotfiles
   stow tmux
   ```
   This symlinks `tmux/.config/tmux/tmux.conf` → `~/.config/tmux/tmux.conf`.

3. **Install TPM (Tmux Plugin Manager)** — not tracked in git, must be cloned fresh per machine
   ```bash
   git clone https://github.com/tmux-plugins/tpm ~/.tmux/plugins/tpm
   ```

4. **Start tmux and install plugins**
   ```bash
   tmux
   ```
   Inside tmux, press `prefix + I` to install all plugins mentioned in configuration. 
   - `tmux-plugins/tpm`
   - `pschmitt/tmux-ssh-split` (SSH-aware splits and windows)
   - `omerxx/tmux-floax` (floating popup shell)
   - `omerxx/tmux-sessionx` (fzf session switcher)
