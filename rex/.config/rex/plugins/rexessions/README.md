# Rexessions

A small SessionX-style session picker for [Rex](https://www.superlogical.com/rex).
A Lua action opens a native floating terminal containing fzf: sessions on the
left, a terminal snapshot on the right. No tmux or background service.

## Requirements

- Rex for macOS with `session.new_layer` and the `session.select` client action.
- `fzf` and `jq` available in your login shell's PATH.
- **Remote Control** enabled in Rex Settings under Rex Server. This permits
  CLI-driven app actions, not only this plugin's session switching.
- A local Rex session. Remote hosts are not aggregated in this version.

Rex's beta API changes; the installed server's `rex api describe` and the app's
`rex -C CLIENT actions` are the source of truth.

## Install

Keep this directory on the machine running the Rex server. Add to
`~/.config/rex/init.lua`, using its actual absolute path:

```lua
dofile(os.getenv("HOME") .. "/projects/rexessions/init.lua").setup({
  key = "ctrl+a>o",
})
```

Then, from a Rex terminal:

```sh
rex config check
rex config reload
```

Press **Ctrl+a, then o**, or find **Rexessions: Switch Session** in the command
palette. To launch from a shell, explicitly target the app and source session:

```sh
rex client ls
rex do rexessions -s SESSION -b SOURCE_BLOCK client_id=CLIENT
```

Use the full app ID from `rex client ls`, not a CLI connection ID. For a custom
action, `-C` alone does not replace the caller in `ctx.client_id`; the explicit
`client_id` argument handles this. Keybinding and palette launches need no argument.

## Keys

| Key | Action |
| --- | --- |
| Type | Fuzzy-search session names |
| Up / Down, Ctrl+p / Ctrl+n | Move selection |
| Enter | Switch the originating Rex app to the selection |
| Escape / Ctrl+c | Cancel |
| Ctrl+/ | Toggle preview |
| Ctrl+u / Ctrl+d | Scroll the preview |

Sessions are sorted by name, with the current session marked. Duplicate names
are safe: selection uses the hidden session ID. With no matches, Enter does not
create anything. Reopen the picker to refresh the list.

## Options

```lua
dofile("/absolute/path/to/rexessions/init.lua").setup({
  key = "ctrl+a>o", -- false: command palette / CLI only
  width = 0.8,     -- fraction of the Rex window
  height = 0.75,
  preview = 0.55,  -- fraction of the popup used by the preview
})
```

The action returns immediately; fzf runs in its own terminal rather than keeping
a Lua action waiting. Closing that terminal ends the picker. On normal exit,
the source pane regains server-side focus without switching the app back.

## Scope and limitations

- Existing sessions only: no create, delete, rename, directory discovery, or remote-host picker.
- Preview is plain text, refreshed when selection changes, not a live terminal.
  It shows the newest 200 lines from the active window's focused terminal,
  falling back to another terminal in that window. The current session previews
  the original pane instead of the picker.
- Rex capture reads the whole scrollback before the last 200 lines are displayed.
  Very large histories can therefore make previews slower.
- Floating layers belong to the session window and are visible to other clients
  viewing it. A picker retains the client that launched it.
- Repeated launches reuse this client's open popup until the configuration is
  reloaded. Close an existing picker before reloading configuration.
- The picker isolates itself from `FZF_DEFAULT_OPTS` and `FZF_DEFAULT_OPTS_FILE`
  so shell-specific tmux, selection, and output settings cannot break it.
- Error messages remain visible until a key is pressed. If switching is refused,
  enable Remote Control yourself; the plugin never changes that setting.

Rex supplies `REX_BIN_DIR` in its terminals. The scripts use that binary rather
than an unrelated `rex` on PATH, and pin CLI calls to the local Unix socket.
The source terminal's running program receives no injected commands.

## Tests

Python is only needed for tests; LuaJIT checks compatibility with Rex's Lua 5.1.

```sh
luajit tests/init.lua "$PWD"
python3 -m unittest discover -s tests -p 'test_*.py' -v
bash -n scripts/picker.sh scripts/preview.sh
```

The automated tests mock Rex and fzf; they do not alter running sessions.

## References

- [Rex Lua API](https://www.superlogical.com/rex/docs/reference/lua)
- [Floating layers](https://www.superlogical.com/rex/docs/reference/api#sessionnew_layer)
- [Client actions and Remote Control](https://www.superlogical.com/rex/docs/customize/actions#calling-other-actions)
- [fzf previews](https://github.com/junegunn/fzf#preview-window)
- [SessionX](https://github.com/omerxx/tmux-sessionx), the interaction model
- [rex-fzf-url](https://github.com/devert/rex-fzf-url), a working example of fzf in Rex
