## Demo clips

Records the animated clips in `assets/` from a real WezTerm window. `assets/CONTEXT.md` explains what each clip shows and why. Each clip runs in a throwaway sandbox (`/private/tmp/dotfiles-demo`): a clone of this repo stowed into a fake `$HOME`, with its own tmux server, atuin history and zoxide data, so your checkout, sessions and history are never touched.

   - `python3 clip1_hero.py && python3 -c "import rec; rec.encode('demo-hero')"` → records and writes `assets/demo-hero.webp`
   - `clip2_shell.py` … `clip8_markdown.py` → the other clips, encoded the same way with their `demo-*` name
   - `DRY=1 python3 clipN_*.py` → rehearse without recording
   - `python3 -c "import rec; rec.encode('demo-hero')"` alone → re-encode from `raw/` (gitignored: raw recordings, key timing and frames) without re-recording
   - `rec.encode('demo-nvim', q=78)` / `rec.encode('demo-fzf', q=80)` → the long clips use a lower quality to stay near 4 MB

Needs: WezTerm, ffmpeg, `img2webp` (`brew install webp`), Google Chrome (renders the key badges), Xcode command line tools (`swiftc`), and Screen Recording permission for the app that runs the script. `clip6_agents.py` runs a real Claude Code task.
