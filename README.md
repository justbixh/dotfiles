<div align="center">

```
    ██████╗  ██████╗ ████████╗███████╗██╗██╗     ███████╗███████╗
    ██╔══██╗██╔═══██╗╚══██╔══╝██╔════╝██║██║     ██╔════╝██╔════╝
    ██║  ██║██║   ██║   ██║   █████╗  ██║██║     █████╗  ███████╗
    ██║  ██║██║   ██║   ██║   ██╔══╝  ██║██║     ██╔══╝  ╚════██║
    ██████╔╝╚██████╔╝   ██║   ██║     ██║███████╗███████╗███████║
    ╚═════╝  ╚═════╝    ╚═╝   ╚═╝     ╚═╝╚══════╝╚══════╝╚══════╝
```

**Clone. Stow. Work.**

*Same terminal. Every machine. Zero setup.*

<img src="assets/demo-hero.webp" width="900" alt="Cloning the repo, stowing every package into a fresh $HOME, then the starship prompt and Neovim">

![Shell](https://img.shields.io/badge/shell-bash%20%7C%20zsh-1a1a2e?style=flat-square&logo=gnubash&logoColor=white)
![Stow](https://img.shields.io/badge/managed%20by-GNU%20Stow-4a9eff?style=flat-square)
![OS](https://img.shields.io/badge/OS-Ubuntu%20%7C%20RHEL%20%7C%20macOS-orange?style=flat-square&logo=linux&logoColor=white)

</div>

## What's this?
A modular, version-controlled terminal environment that reproduces the same
developer workflow on every new machine you log in to. Each tool lives in its own
GNU Stow package, so you can install everything with one command or pick only
what you need. Supported on macOS, Ubuntu and all major distros,
Idempotent. Safe to re-run. Doesn't nuke your existing configs.


- **Reproducible:** one repo is the single source of truth for shell, editor,
  prompt, multiplexer, file manager, and Git configuration.
- **Modular:** every top-level directory is an independent Stow package that
  mirrors `$HOME`.
- **Safe:** symlink-based, idempotent, and safe to re-run. Stow refuses to
  overwrite existing files, and machine-specific settings stay in untracked
  local files.


## What you get

| Area | Tools |
| --- | --- |
| Shell | zsh, bash, Starship prompt, atuin history, zoxide |
| Editor | Neovim (LazyVim) |
| Terminal | WezTerm, tmux |
| Files and search | yazi, fzf, fzf-git, fd, ripgrep, bat, eza |
| Git | lazygit, shared Git config |
| System | btop, procs, ncdu, duf, Nerd Font |

The full list is in `macos/Brewfile`.

<br>
<div align="center">
*Built for devs who SSH into too many machines and got tired of reconfiguring everything.*
</div>
<br>


## See it in action

### Shell
![Syntax highlighting, autosuggestions, atuin history, zoxide and zsh-vi-mode](assets/demo-shell.webp)

### Git in the prompt
![A new branch, modified and untracked files in the starship prompt, then Ctrl+O opens a file in Neovim](assets/demo-git.webp)

### fzf everywhere
![Ctrl+P finds files anywhere while Ctrl+\ cycles the preview, Ctrl+O finds files here, Alt+C jumps into a folder, Ctrl+T inserts a path, and ** with Tab completes files or processes to kill](assets/demo-fzf.webp)

### tmux
![Split with a file tree, pane hopping, floating scratch shell running a server, lazygit popup, Alt+n windows and sessionx](assets/demo-tmux.webp)

### Neovim and yazi
![Lazy plugin update, Ctrl+P into buffers, explorer, project grep, and yazi with image previews and rename](assets/demo-nvim.webp)

### Markdown: edit in Neovim, preview with glow
![A note edited in Neovim on the left while glow renders it on the right, then glow finds and opens a markdown file in the repo](assets/demo-markdown.webp)

### Agents: herdr and Claude Code
![Claude Code edits a file inside herdr while another pane runs a command, then lazygit reviews the change](assets/demo-agents.webp)


## Quick Start

### 1. Clone

```shell
git clone https://github.com/justbixh/dotfiles.git ~/dotfiles
```

### 2. Check which tools are installed

```bash
bash ~/dotfiles/more/check.sh
```

### 3. Install tools

**macOS** (installs everything in the Brewfile; comment out what you do not need):

```bash
# install Homebrew first if needed: https://brew.sh
brew bundle --file=~/dotfiles/macos/Brewfile
```

**Ubuntu / RHEL:** install the tools reported as missing by `check.sh`
using your package manager.

**Nerd Font (MesloLGS):** the WezTerm, tmux and starship icons need `MesloLGS Nerd Font Mono`.
On macOS the Brewfile installs it (`font-meslo-lg-nerd-font`). On Linux:

```bash
mkdir -p ~/.local/share/fonts
curl -fLo /tmp/Meslo.zip https://github.com/ryanoasis/nerd-fonts/releases/latest/download/Meslo.zip
unzip -o /tmp/Meslo.zip 'MesloLGSNerdFontMono-*' -d ~/.local/share/fonts
fc-cache -f
```

On Windows (WezTerm + WSL), install it on Windows itself: download `Meslo.zip` from the
[Nerd Fonts releases](https://github.com/ryanoasis/nerd-fonts/releases/latest), then right-click the
`MesloLGSNerdFontMono-*.ttf` files → **Install for all users**.

### 4. Stow

```bash
# stow a single package
cd ~/dotfiles && stow zsh

# stow all
cd ~/dotfiles && stow fzf nvim starship tmux yazi wezterm git zsh claude herdr rex

# restow (re-links everything, safe to re-run)
cd ~/dotfiles && stow --restow fzf nvim starship tmux yazi wezterm git zsh claude herdr rex

# unstow (removes symlinks)
cd ~/dotfiles && stow --delete zsh

# dry run — see what would happen without doing it
cd ~/dotfiles && stow --simulate zsh
```

### 5. Switch to zsh

```bash
chsh -s "$(which zsh)"
# then log out and back in
```

## Offerings

|Key|Action|Status|
|---|---|---|
|`Ctrl+P`|fuzzy search files across the system and open them in nvim|fzf-script|
|`Ctrl+O`|fuzzy search files under the current directory and open them in nvim|fzf-script|
|`Ctrl+G`|jump to a frequently used folder (zoxide)|config|
|`Ctrl+T`|pick a file path and paste it on the command line|fzf default|
|`Alt+C`|pick a folder under the current directory and `cd` into it|fzf default|
|`Ctrl+\`|inside any fzf picker, move the preview below, hide it, or put it back|config|


## Claude Code status line

`claude/.claude/statusline-two-line.sh` mirrors the starship prompt and adds session info; `statusline-compact.sh` is the same on one line; `statusline-three-line.sh` replaces the usage percentages with a third line of limit bars. Point `statusLine.command` in `~/.claude/settings.json` at any of them:

```
dotfiles  main  4  1
Opus 5.5 · ctx 84k · 5h 6% · 7d 1% · cache 21:17
  ⏵⏵ auto mode on (shift+tab to cycle)
```

|Segment|Shows|
|---|---|
|`dotfiles main ...`|directory, git branch and status (same glyphs as starship)|
|`Opus 5.5`|current model|
|`ctx 84k`|tokens in the context window|
|`5h 6% · 7d 1%`|plan usage for the 5-hour and weekly limits|
|`cache 21:17`|prompt cache is warm until then; `cache cold` once it expires|
|`5h ▰▰▰▱│▱ 37% 2h10m ↻1:30p`|three-line only: limit usage bar (green, yellow over 50%, red over 80%), `│` marks how much of the window has passed, then time left and the reset time; `cache cold in 4m` replaces the cache clock time|

The second line is Claude Code's own mode indicator. The script is wired up via `statusLine` in the untracked `~/.claude/settings.json`.

To install only the status line on another machine (with or without a Nerd Font), paste the prompt in [`docs/claude-statusline-prompt.md`](docs/claude-statusline-prompt.md) into Claude Code there.


## Repository layout

```
dotfiles/
├── claude
│   └── .claude
│       ├── statusline-compact.sh
│       ├── statusline-three-line.sh
│       └── statusline-two-line.sh
├── fzf
│   └── .config/fzf
│       ├── bin
│       │   └── ff
│       └── fzf.zsh
├── git
│   └── .config
│       └── git
│           └── config
├── herdr
│   └── .config
│       └── herdr
│           └── config.toml
├── macos
│   ├── Brewfile
│   └── macos-defaults.sh
├── nvim
│   └── .config
│       └── nvim
│           ├── lua/
│           ├── .neoconf.json
│           ├── init.lua
│           ├── lazy-lock.json
│           ├── lazyvim.json
│           └── stylua.toml
├── rex
│   └── .config
│       └── rex
│           └── init.lua
├── starship
│   └── .config
│       └── starship
│           └── starship.toml
├── tmux
│   └── .config
│       └── tmux
│           └── tmux.conf
├── wezterm
│   └── .config
│       └── wezterm
│           ├── wezterm.lua
│           └── wezterm.win.lua
├── yazi
│   └── .config
│       └── yazi
│           └── yazi.toml
├── zsh
│   ├── .zshrc
│   └── .config
│       └── zsh
│           ├── functions.zsh
│           └── plugins.zsh
├── .gitignore
├── .stowrc
└── README.md
```

> Each top-level directory is a stow package. The internal structure mirrors `$HOME`, so stow knows exactly where to place every symlink.

## post stow

```
$HOME/
  .zshrc
  .local.zshrc  # .gitignore'd
  .claude/statusline-two-line.sh
  .claude/statusline-compact.sh
  .claude/statusline-three-line.sh
  .config/
    git/config
    herdr/config.toml
    rex/init.lua
    nvim/
    fzf/fzf.zsh
    starship/starship.toml
    tmux/tmux.conf
    wezterm/wezterm.lua
    yazi/yazi.toml
    zsh/
      functions.zsh
      plugins.zsh
```

<div align="center">
With love, Bishnu
</div>