# tmux panes are login shells; `.zlogin` controls the logo

We removed `set -g default-command "${SHELL}"` so tmux starts panes as login shells again, and `.zlogin` decides where the logo prints: it returns early in non-interactive shells (Rex loads the environment through one before running the scratch pane's `zsh -i`) and inside tmux. This keeps the "show it or not" rule in one zsh file instead of spread over tmux and Rex settings.

## Considered Options

- Keep `default-command` (common on macOS): every pane non-login, so `.zlogin` never runs in tmux. Rejected to keep the control in `.zlogin`.
- Start the Rex scratch pane with `shell = "none"`: also quiet, but needs no `.zlogin` guard, so the rule would live in Rex instead.

## Consequences

- Login shells run `/etc/zprofile`'s `path_helper`, which can push `/usr/bin` ahead of Homebrew. Tested: `PATH` still starts with `/opt/homebrew/bin`. Recheck if commands resolve to the system versions inside tmux.
