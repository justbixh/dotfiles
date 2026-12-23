# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What this is

A personal dotfiles repo managed with GNU Stow, used on macOS and WSL (the Ubuntu/RHEL paths exist but are untested). There is no build or test suite; "testing" a change means re-stowing/reloading the tool and looking at it.

## Layout and stow model

- Every top-level directory (`zsh`, `tmux`, `nvim`, `wezterm`, `yazi`, `starship`, `fzf`, `git`, `claude`, `herdr`, `rex`) is an independent Stow package whose internal tree mirrors `$HOME`. E.g. `tmux/.config/tmux/tmux.conf` becomes `~/.config/tmux/tmux.conf`. New config files must be placed at the mirrored path inside the right package.
- `.stowrc` sets `--no-folding` (every file is linked on its own, so apps writing into `~/.config/<tool>` never write into the repo) and ignores the tmux/zsh `plugins/` checkouts. Run stow from `~/dotfiles`: Stow targets its parent (`$HOME`). A new file in a package needs a restow to be linked. `macos/` (`Brewfile`, `macos-defaults.sh`) and `docs/` (ADRs, stowing guide, notes on removed features, a paste-in prompt that installs the status line elsewhere) are not stow packages and are not in the documented stow list.
- Because files are symlinked, editing the repo file edits the live config.
- Machine-specific settings go in untracked files (e.g. `~/.local.zshrc`). Plugin checkouts live in `~/.config/zsh/plugins/` and `~/.config/tmux/plugins/`, outside the repo (ignored in `.stowrc`; the matching `.gitignore` entries are a safety net).

## Commands

```bash
cd ~/dotfiles && stow <pkg>                      # link one package
stow --restow fzf nvim starship tmux yazi wezterm git zsh claude herdr rex   # relink all (idempotent)
stow --simulate <pkg>                            # dry run
stow --delete <pkg>                              # unlink
bash more/check.sh                               # report which required tools are installed
brew bundle --file=macos/Brewfile                # macOS tool install
tmux source-file ~/.config/tmux/tmux.conf        # reload tmux (or prefix + R)
```

## Architecture notes

- **tmux** (`tmux/.config/tmux/tmux.conf`): plugins via TPM (`run tpm/tpm` stays at the bottom; only the `popup-style` override follows it, since TPM loads Catppuccin, which sets popup colors). The right status bar is built manually from pill segments (rounded Nerd Font caps, `@thm_*` colors, Material Design icons); several earlier themes are kept commented out. `scripts/quote.sh` supplies the quote-of-the-day pill; the battery pill tries `pmset` (macOS), then `/sys/class/power_supply/BAT*` (Linux), else shows `AC`. `more/vm/tmux.conf` is a plugin-free copy of the keymap for stock servers (tmux 2.7+, ANSI-only status bar, Ctrl+h/j/k/l via vim-tmux-navigator's manual snippet), so a key change usually goes there too; features newer than 2.7 need an `if-shell` version check.
- **zsh**: `zsh/.zshrc` sets up options, keybindings and tool hooks (atuin, zoxide, starship), then at the bottom sources, in order, `fzf/fzf.zsh`, `plugins.zsh`, `functions.zsh` and the untracked `~/.local.zshrc`. `plugins.zsh` downloads plugins from GitHub into the gitignored `plugins/` dir, sources zsh-vi-mode (which wipes all bindkeys on init, so keybindings must be defined in `zvm_after_init` in `.zshrc`) and runs `compinit`; keep hooks above it. Tools expected: starship, atuin, zoxide, fzf, eza, bat, fd, ripgrep. `.zlogin` prints the logo once per terminal process (marker in `$TMPDIR`) and never in non-interactive shells or tmux (`docs/adr/0003`); `.hushlogin` silences macOS's "Last login". `more/vm/aliases.sh` is a bash-only copy of the `.zshrc` alias blocks for stock servers (same block order and names, stock tools only), so a general-purpose alias added to `.zshrc` may belong there too.
- **fzf**: `fzf/.config/fzf/bin/ff` is the single file picker; it owns the search roots and the exclude list and only prints the picked paths (`ff` = system roots, `ff .` = current dir). The `ff-widget` / `ff-here-widget` widgets in `fzf.zsh` turn the picks into an `nvim <files>` command line (Ctrl+P / Ctrl+O, bound in `zvm_after_init`). Scripts in `bin/` run under macOS bash 3.2: no `printf '\u'`, and empty arrays under `set -u` need `${arr[@]+"${arr[@]}"}`.
- **nvim**: LazyVim-based (no extras enabled in `lazyvim.json`; Java support was removed, `docs/nvim-java.md` has how to restore it); custom config in `lua/config/` and `lua/plugins/`. Snacks.nvim (`lua/plugins/snacks.lua`) provides the picker and file explorer, not Telescope/Neo-tree. Clipboard in `options.lua` only overrides WSL (win32yank); macOS/Linux use Neovim's default provider (pbcopy/pbpaste locally, OSC 52 over SSH), because a forced OSC 52 paste times out in Rex. `Ctrl+h/j/k/l` is decided in `lua/plugins/tmux-navigator.lua` (our own edge check, then `tmux select-pane` or `rex focus`; see `docs/adr/0002`) and needs the multiplexer half too: the vim-tmux-navigator line in `tmux.conf`, the `navigate` action in Rex's `init.lua`.
- **claude**: only the Claude Code status line scripts (needs `jq`): `statusline-two-line.sh` and `statusline-compact.sh` differ only in the final `printf`, so edit both; `~/.claude/settings.json` stays untracked and picks one via `statusLine.command`. Their git segment mirrors `starship.toml` (same Nerd Font glyphs, written as `\xHH` byte escapes because macOS bash 3.2 `printf` has no `\u`), so update both together.
- **herdr** (`herdr/.config/herdr/config.toml`): its keymap mirrors `tmux.conf` (same prefix, `h/j/k/l` focus, `H/J/K/L` swap, `r` resize mode, `R` reload, `Alt+1..9`, `s`, `g`, `` ` `` popups), as does Rex's (`docs/adr/0001`), so a key change in one usually needs the same change in the others; the herdr README's "Differences from tmux" section lists the gaps. Check and apply with `herdr config check`, then `herdr server reload-config`.
- **rex** (`rex/.config/rex/init.lua`, Lua): the same tmux keymap as `ctrl+b>key` sequences plus a `resize` key mode. Custom actions: `navigate` (`Ctrl+h/j/k/l`, hands the key to vim, fzf or atuin found by vim-tmux-navigator's `ps` check, whose pattern must match `@vim_navigator_pattern` in `tmux.conf`, and to any program in a floating layer, like a tmux popup; `repeats = true` keeps a held key firing), `lazygit` and `scratch` (floating layers; scratch toggles/minimizes and runs `zsh -i`), `sessions` (`ctrl+b>s`, opens `bin/rex-sessions`, an fzf picker that switches with `rex -C <app> do session.select`, so Rex's Remote Control setting must be on; `docs/adr/0004`). Apply with `rex config check` then `rex config reload`. On this build `rex.block(id):method{}` fails, so use `rex.call(...)`, and an action must return quickly: Rex cancels it after about 30 s. There is no `io.popen`/`os.execute`; `rex.exec{argv}` runs a command and returns `{ok, code, stdout, stderr}`. The terminal `process` call's `foreground` misses programs started from a shell function or script (`tt` reports `zsh`, `ff` reports `bash`), so to learn what runs in a pane, `ps` its tty (found from `child.pid`). To test a binding without a keyboard, `rex -C <app client> do <action> -b <block> --origin key` runs it as the key would (`rex block send-key` skips Rex's bindings); `pane.send_key`/`pane.focus` act on the window the app is showing, so first switch the app to the test window with `rex -C <app> do session.select session_id=… window_id=…`. In tmux, `send-keys -K -c <client>` goes through the key tables.
- **starship**: config lives at `~/.config/starship/starship.toml`, not starship's default path; `.zshrc` points at it with `STARSHIP_CONFIG`.
- **wezterm**: `wezterm.lua` is the macOS/Linux config; `wezterm.win.lua` is a separate Windows-host config that launches WSL Ubuntu.
- **Theme**: the `colors` table in `wezterm.lua` / `wezterm.win.lua` is the palette. zsh, starship and bat (`BAT_THEME="ansi"`) only use ANSI colors, so they follow it. tmux stays Catppuccin Mocha because the status bar pills use its `@thm_*` colors.
- **Nerd Font** is required for tmux/starship/wezterm glyphs. When editing files with private-use-area icons, write them with escapes (e.g. Python `"\U000f0079"`), since they are invisible in many editors and easy to lose. Install steps (macOS, Linux, Windows) are in `README.md` step 3.
- **git**: `git/.config/git/config` uses `includeIf "gitdir:..."` to load per-directory identities from untracked `~/.gitconfig.work` (see its README).
- **demo clips**: `assets/demo-*.webp` (embedded in `README.md`) are real WezTerm recordings made by the scripts in `more/demo/`, which run each take in a throwaway sandbox under `/private/tmp/dotfiles-demo`. `assets/CONTEXT.md` lists what every clip shows and the decisions behind them; read it before changing or re-recording a clip.
- READMEs in `tmux/.config/tmux/`, `herdr/.config/herdr/`, `nvim/.config/nvim/` and `git/.config/git/` document keybindings and per-package dependencies not covered by Stow; the top-level `README.md` "Offerings" table lists the shell-level keys. Update the relevant README when a keybinding changes.

## Conventions

- `.zshrc` sets `noclobber` and aliases `cat` → `bat`, `rm` → `trash`, `cp`/`mv` → `-i`, so in shell commands use `command cat`, `command rm`, `command cp` and `>|` to overwrite.
- Commits follow [Conventional Commits](https://www.conventionalcommits.org): `type(scope): subject`, imperative mood, lowercase, no trailing period, one logical change per commit.
- Decisions that are hard to reverse, surprising, and a real trade-off are ADRs in `docs/adr/` (`NNNN-slug.md`, a short paragraph; add `Status: superseded by NNNN` instead of deleting). Update them in the same change as the config they describe.
- New comments and README lines copy the format of their neighbours (tmux.conf section comments are one short line; README keybinding lists use `` `prefix + x` → action ``). Don't add notes that only call out the change being made.
