# Install the Claude Code status line elsewhere

Paste this into Claude Code on the machine that should get the status line:

```text
Install this Claude Code status line for me. Don't ask me anything: choose sensible defaults and tell me at the end.
https://raw.githubusercontent.com/justbixh/dotfiles/main/claude/.claude/statusline-two-line.sh

1. If jq is missing, install it with this machine's package manager.
2. Download the script to ~/.claude/statusline.sh.
3. Look for an installed Nerd Font (fc-list, ~/Library/Fonts, /Library/Fonts, or the Windows font
   folders under WSL). If there is none, edit the git segment: drop the branch icon and replace the
   other icons with ⇡ ahead, ⇣ behind, + staged, ! modified, ? untracked, ✘ deleted, = conflicted, $ stashed.
4. In ~/.claude/settings.json, set statusLine to
   {"type": "command", "command": "bash ~/.claude/statusline.sh"}
   and keep every other setting.
5. Run the script on sample JSON with rate_limits and prompt_cache, then tell me what you installed,
   whether you kept the Nerd Font icons, and any statusLine setting you replaced.
```

For everything on one line, use `statusline-compact.sh` in the link instead.

## Expected output

With a Nerd Font:

![Status line with a Nerd Font](../assets/statusline-nerd-font.png)

Without a Nerd Font, the git icons become plain symbols:

![Status line without a Nerd Font](../assets/statusline-no-nerd-font.png)
