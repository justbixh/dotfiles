# Install the Claude Code status line elsewhere

Paste this into Claude Code on the machine that should get the status line:

```text
Install this Claude Code status line for me:
https://raw.githubusercontent.com/justbixh/dotfiles/main/claude/.claude/statusline-three-line.sh

1. Make sure jq is installed; install it if not.
2. Download the script to ~/.claude/statusline.sh.
3. Print the glyph U+E0A0 and ask me if it shows as a git branch icon.
   If not, I have no Nerd Font: in the git segment, drop the branch icon and
   replace the other icons with ⇡ ahead, ⇣ behind, + staged, ! modified,
   ? untracked, ✘ deleted, = conflicted, $ stashed.
4. In ~/.claude/settings.json, set statusLine to
   {"type": "command", "command": "bash ~/.claude/statusline.sh"}
   and keep every other setting.
5. Run the script on sample JSON with rate_limits and prompt_cache, and show me the output.
```

## Expected output

With a Nerd Font:

![Status line with a Nerd Font](../assets/statusline-nerd-font.png)

Without a Nerd Font, the git icons become plain symbols:

![Status line without a Nerd Font](../assets/statusline-no-nerd-font.png)
