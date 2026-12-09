# Demo clips: context

Read this before adding, changing or re-recording any `assets/demo-*.webp` clip. It records how the clips are made and every decision already taken, so a new request ("add X to the tmux clip", "re-record the hero") can be done without asking again.

## What the clips are

Animated WebP recordings of the real WezTerm window, embedded in `README.md` (hero under the tagline, the rest under "See it in action"). WebP loops silently on GitHub with no play button; GitHub strips HTML/JS, so a page animation would not play.

| File | Script | Shows (in order) |
| --- | --- | --- |
| `demo-hero.webp` | `clip1_hero.py` | macOS default prompt, real `git clone` from GitHub, `cd dotfiles && stow …` with stow's `LINK:` lines, `exec zsh -l` (penguin + starship), `nvim` dashboard with the custom logo |
| `demo-shell.webp` | `clip2_shell.py` | syntax highlighting (`lazygi` red → `lazygit` green), `glo` + `Ctrl+E` autosuggestion → `glot -n 8`, atuin `Ctrl+R` → `check` → runs `bash more/check.sh`, `z nv` + `cl lua`, zsh-vi-mode: `curl -s localhost:3000/health`, `Esc 3b cw 8080`, returns `{"status":"ok"}` |
| `demo-git.webp` | `clip3_git.py` | `gsw -c feature/zsh-aliases` (branch in prompt), append `alias ktop='kubectl top pod'` (modified icon), `touch notes.md` (untracked icon), `Ctrl+O` → `zshrc` → nvim, `G` shows the gitsigns mark |
| `demo-fzf.webp` | `clip7_fzf.py` | `Ctrl+P` finds `starship.toml` anywhere and shows the `Ctrl+\` preview toggle first (below → hidden → back), `Ctrl+O` finds `Brewfile` in this folder, `Alt+C` into `nvim/lua`, `Ctrl+T` → `bat -r :12 plugins/tmux-navigator.lua`, `nvim **<Tab>`, `kill -9 http.server**<Tab>` |
| `demo-tmux.webp` | `clip4_tmux.py` | `prefix+v` split running `ltree 3 nvim/.config/nvim`, `Ctrl+H/L` pane hops, `` prefix+` `` floax running `python3 -m http.server 8000` (hidden while it runs), `prefix+g` lazygit stage + commit `feat(zsh): add ktop alias for kubectl top`, `Alt+2` btop, `Alt+1`, `prefix+s` sessionx |
| `demo-nvim.webp` | `clip5_nvim.py` | dashboard `l` → Lazy, `U` update (3x), `:qa` restart, `Space e` explorer, `Ctrl+P` opens README.md, Brewfile, check.sh as buffers, `Shift+H/L`, `Space f b`, `Space /` grep `vim-tmux`, yazi into `assets/` (image previews) and `r` rename `ss02.png` → `nvim-dashboard.png` |
| `demo-markdown.webp` | `clip8_markdown.py` | tmux split: nvim editing `~/notes/ideas.md`, right pane `glow -w 50 ideas.md`; add a "Next up" checklist, `:w`, `Ctrl+L`, `↑ Enter` re-renders; then `prefix+z` zooms the pane, `glow ~/dotfiles` picker, filter `readme`, open full width, scroll |
| `demo-agents.webp` | `clip6_agents.py` | `herdr`, `claude` with the two-line status line, task "add a kgs alias for kubectl get svc …", `prefix+-` split running `glot -n 6`, Claude asks before editing `.zshrc` → `Ctrl+K` + `Enter` approves, 4x while it works, `prefix+g` lazygit shows the diff |

## How they are recorded

The recorder lives in `more/demo/` (see its README for commands and requirements). In short:

- **Raw recordings** (full-quality video, key timing, frames) live in `more/demo/raw/`, which is gitignored. Any clip can be re-encoded from there without re-recording; keep them.
- **Real WezTerm, screen-captured.** `rec.py` starts WezTerm with `more/demo/demo-wezterm.lua` (the real `wezterm.lua`, only the startup size changed to 1166×800 pt, the size Bishnu uses), types with `wezterm cli send-text`, and records the window with ffmpeg (`avfoundation`, screen index 2 = the main 5K display, 2× scale). Needs Screen Recording permission for the app running the script (Orca).
- **Sandbox, never the real setup.** Every take rebuilds `/private/tmp/dotfiles-demo`: a clone of this repo's `main` stowed into a fake `$HOME`, with its own tmux server (`TMUX_TMPDIR`), atuin/zoxide data (`XDG_DATA_HOME`), nvim state, and copies of `.gitconfig.local`, lazygit state and btop config. `/private/tmp` (not `/tmp`) so tools abbreviate paths to `~`. The hero alone clones from GitHub, so it only shows what is pushed.
- **Encoding.** ffmpeg frames at 20 fps, 1800 px wide, `img2webp` lossy q 90 (q 78 for the Neovim clip, q 80 for fzf) with `-exact`, `-sharp_yuv` and a keyframe every 40 frames. Without `-exact`, lossy animated WebP alters the pixels it treats as unchanged and leaves smears on later frames (very visible in Lazy's scrolling update log). Clips with key presses get a 120 px band under the window (terminal background colour) with key badges rendered by headless Chrome; a badge ends when the next starts.
- **Speed.** Real speed everywhere. Only waiting is sped up, via `t.fast(n)` (Lazy update 3x, Claude working 4x), and a badge says so.

## Decisions already made (keep them)

- Clarity: the window is already captured at full retina resolution and GitHub shrinks clips to its ~880 px column, so a bigger window adds nothing. Bigger fonts were rejected: panes get too cramped. Clarity work goes into the encoder settings instead.

- Real, photo-realistic recordings, not hand-drawn SVG. The old `assets/demo.svg` mock is unused.
- Hero: the config's own window size at real speed was the first approved take; all clips were later re-recorded at 1166×800 pt. Do not speed up the hero.
- Show the real name (`bishnu`), paths and email; never show secrets. Real atuin history contains API calls with auth headers, so shell clips use a curated history (`seed_history`). `kill **` lists every process with full command lines (other apps' arguments, even account IDs), so the fzf clip sets `FZF_COMPLETION_OPTS=--exact` in the sandbox only, types `kill -9 http.server**`, and gives the throwaway server a unique port (9137). Run the recording with a short command that does not itself contain `http.server`, or that shell shows up as a match too. Check the picker frames before shipping.
- Aliases used in clips must not already exist in `.zshrc` (`k` does; `ktop` and `kgs` did not).
- tmux clip: a small tree beside nvim, not a `git diff` (too cramped); scratch shell runs a dev server, not `ls`.
- Neovim clip: `Space Space` is *recent files* in this config (empty in a sandbox), so files are opened with `Ctrl+P`; Ctrl+P skips hidden folders, so pick files outside `.config/`.
- fzf clip: the preview toggle (`Ctrl+\`) is the first thing shown, on `Ctrl+P`'s long paths where moving the preview below helps most; the short `Ctrl+O` pick has no toggle. `Ctrl+/` is not bound.
- glow: the `glow -w 110 -p` alias is in the untracked `~/.local.zshrc`; the sandbox runs plain glow. glow's picker skips hidden folders.
- Dropped ideas: tmux-resurrect/continuum restart demo (continuum did not auto-restore reliably), SSH-aware splits, OSC 52.
- Neovim plugin updates in clips run on a clonefile copy of `~/.local/share/nvim`, never the real one.

## Gotchas

- Claude Code (agents clip) needs the real `$HOME` for its Keychain login: the sandbox `~/.local.zshrc` wraps `claude` with `HOME=<real home> … --permission-mode acceptEdits`. Its header therefore shows the sandbox path, and it writes its transcript and folder trust into the real `~/.claude`. It always asks before editing shell rc files, even with accept-edits.
- After a Lazy update nvim is busy rebuilding treesitter parsers and drops keys; the Neovim clip restarts nvim (`:qa`, `nvim`) before continuing.
- `wezterm cli` must target the demo window's own socket (`WEZTERM_UNIX_SOCKET=gui-sock-<pid>`); the default can be stale.
- Stow folding on a fresh machine: if `~/.claude` or `~/.config/herdr` does not exist before stowing, stow links the whole folder into the repo and Claude/herdr runtime files land there. The sandbox pre-creates both.

## Changing a clip

1. Edit `more/demo/clipN_*.py` (keys via `t.type`, `t.key(seq, "Keys|description")`, `t.send`).
2. Rehearse: `DRY=1 python3 clipN_*.py` (prints the final screen, no recording).
3. Record and encode: `python3 clipN_*.py && python3 -c "import rec; rec.encode('demo-…')"`.
4. Check stills from `more/demo/raw/demo-…-frames/` before replacing anything, then update this file and the README alt text if the content changed.
