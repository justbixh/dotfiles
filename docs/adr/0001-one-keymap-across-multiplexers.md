# tmux is the reference keymap; herdr and Rex mirror it

The same muscle memory has to work in tmux, herdr and Rex, so `tmux.conf` is the source of truth and `herdr/.config/herdr/config.toml`, `rex/.config/rex/init.lua` and the plugin-free `more/vm/tmux.conf` for stock servers copy its bindings (`ctrl+b` prefix, `h/j/k/l` focus, `H/J/K/L` swap, `r` resize mode, `R` reload, `s` sessions, `g` lazygit, `` ` `` scratch, `Alt+1..9`). A key change in one is made in the others. Where a tool cannot match, the gap is written down (herdr README "Differences from tmux") rather than picking a different key.

## Consequences

- `H/J/K/L` swap and `r` enters resize mode, unlike most published tmux configs where they resize and reload; that choice came from herdr's defaults.
