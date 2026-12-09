## Features

   - Keymap mirrors `tmux/.config/tmux/tmux.conf`, so switching between tmux and herdr needs no relearning. Anything not listed below is herdr's default, which already matches tmux (`c`, `v`, `-`, `n`, `p`, `z`, `x`, `[`, `w`, `?`).


## Keybindings

   - Prefix is `C-b` (unchanged from default).
   - `prefix + h/j/k/l` → move between panes (also Ctrl+h/j/k/l works)
   - `prefix + H/J/K/L` → swap panes
   - `prefix + r` → resize mode
   - `prefix + R` → reload config
   - `prefix + d` → detach
   - `prefix + 1..9` or `Alt+1..9` → jump to tab n
   - `prefix + s` → goto picker (settings moved to `prefix + S`)
   - `prefix + g` → lazygit popup (requires `lazygit` installed separately)
   - `` prefix + ` `` → scratch shell popup

   Reload after editing: `herdr config check`, then `herdr server reload-config`.


## Differences from tmux

   - Ctrl+h/j/k/l is grabbed by herdr everywhere, so Neovim's own split navigation and the shell's Backspace/Enter/clear-screen on those keys stop working inside herdr. Drop the `ctrl+` entries from `focus_pane_*` in `config.toml` to get them back.
   - `prefix + H/J/K/L` swaps panes here, while tmux resizes them; `prefix + r` enters resize mode here, while tmux reloads the config.
   - No equivalent of `prefix + Space` (cycle layouts).
