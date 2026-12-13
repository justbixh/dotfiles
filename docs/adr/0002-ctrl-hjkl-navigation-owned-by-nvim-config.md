# Ctrl+h/j/k/l pane navigation is decided by our nvim config

`Ctrl+h/j/k/l` moves between nvim splits and, at the last split, to the next tmux or Rex pane. We keep vim-tmux-navigator installed but turn its mappings off (`tmux_navigator_no_mappings`) and decide the edge ourselves in `nvim/.config/nvim/lua/plugins/tmux-navigator.lua`, then call `tmux select-pane` or `rex focus`. The plugin's own logic asks nvim for the window to the left, and from a floating window (the Snacks explorer list) nvim answers with the wrong window, so the key never left the file tree in either multiplexer. A float attached to a window is measured from that window.

The multiplexer half stays: tmux passes the key to nvim through the vim-tmux-navigator line in `tmux.conf`, and Rex through the `navigate` action in `init.lua`, which passes the key on when the pane's foreground process is `nvim` or `vim`, or the pane is in a floating layer (like a tmux popup).

## Consequences

- Rex takes `Ctrl+h/j/k/l` in every other program in a tiled pane, so the shell loses `Ctrl+l` (clear) and `Ctrl+k` (kill to end of line), as it already did in tmux.
- Inside the Snacks explorer, `Ctrl+j/k` stay Snacks' list up/down; only `h` and `l` leave the tree.
