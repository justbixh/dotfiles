# Rex session picker is our own fzf script, and Rex actions never wait

`ctrl+b>s` opens `rex/.config/rex/bin/rex-sessions` (fzf: open, `ctrl-r` rename, `alt-backspace` delete, unknown name creates a session in the zoxide match) in a floating pane. The script switches sessions with `rex -C <app> do session.select`, which Rex only accepts with **Remote Control** turned on (Rex Settings, General); this is a setup requirement on every machine, not something the repo can set.

We tried avoiding Remote Control by having the Lua action wait for the picker's answer and switch through `rex.client.queue`. Rex cancels an action after about 30 seconds; the app stalled, replayed the queued keys, closed a session and tried to stop the server. So: a Rex action must return immediately, and anything long runs in its own pane or a detached command.

## Considered Options

- omerxx/rexessions: vendored, then removed. Upstream has no license file, it could not create sessions, and our patches made the copy drift.
- Rex's native palette (`rex.ui.pick`): looks native, but cannot take our `ctrl-r` / `alt-backspace` keys inside the list.
