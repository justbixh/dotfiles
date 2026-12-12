# Config notes

Only the deviations that can break something or cost real time to debug. Add an entry when a change needs a workaround or caused a problem; cosmetic choices and anything already explained in an ADR (`docs/adr/`) or `CLAUDE.md` stay out. `more/` is never stowed.

Status: **kept** (still in place), **reverted** (tried and undone), **watch** (kept, but has a known risk).

## zsh

### `noclobber` and `cat`/`rm` aliases
- Where: `zsh/.zshrc` (`setopt noclobber`, `cat` → `bat`, `rm` → `trash` on macOS, plus `cp -i` / `mv -i`).
- Cost: scripts, agents and pasted commands break. `>` refuses to overwrite, `rm -rf` goes to `trash` and fails on its flags. Use `command cat`, `command rm` and `>|`.
- Status: watch.

## tmux

### Panes are login shells
- Where: `tmux.conf` (no `default-command`), see `docs/adr/0003`.
- Risk: login shells run `/etc/zprofile`'s `path_helper`, which can move `/usr/bin` ahead of Homebrew. Tested fine; if tools resolve to system versions inside tmux, this is why.
- Status: watch.

## Neovim

### Do not force the OSC 52 clipboard
- Where: `nvim/.config/nvim/lua/config/options.lua`.
- What broke: a forced OSC 52 provider makes paste ask the terminal for its clipboard. Rex never answers, so every `p` under `clipboard=unnamedplus` showed "Timed out waiting for a clipboard response from the terminal".
- Now: only WSL is overridden (win32yank); macOS/Linux use Neovim's default (pbcopy/pbpaste locally, OSC 52 over SSH).
- Status: reverted.

## Rex

### Ctrl+h/j/k/l grabbed everywhere
- Where: `rex/.config/rex/init.lua`, the `navigate` action.
- Cost: the shell loses `Ctrl+l` (clear) and `Ctrl+k` (kill to end of line); `less`, `lazygit` and other programs never see the keys. Only nvim/vim get them passed through.
- Status: watch.

## Stow

### `.stowrc` uses `--no-folding`
- Without it, Stow links a whole missing folder as one symlink, so apps writing into `~/.config/<tool>` (or `~/.claude`) write into the repo.
- Cost: a file added to a package is not linked until that package is restowed. The tmux/zsh `plugins/` checkouts are ignored (`--ignore=\.config/(tmux|zsh)/plugins`), so TPM and `plugins.zsh` download them into `$HOME` instead. Stow's `--ignore` is matched against the path, so a bare `plugins` would also drop `nvim/lua/plugins`.
- The repo must live at `~/dotfiles`, because Stow targets the parent of the stow directory.
- Status: kept.
