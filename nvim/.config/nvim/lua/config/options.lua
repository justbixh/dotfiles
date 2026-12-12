-- Options are automatically loaded before lazy.nvim startup
-- Default options that are always set: https://github.com/LazyVim/LazyVim/blob/main/lua/lazyvim/config/options.lua
-- Add any additional options here

-- ── Clipboard ─────────────────────────────────────────────────────────────────
-- Use the system clipboard for all yank/delete/paste operations (y, d, p, etc.)
vim.opt.clipboard = "unnamedplus"

if vim.fn.has("wsl") == 1 then
  -- WSL: win32yank bridges WSL → Windows clipboard
  -- Install: copy win32yank.exe to ~/.local/bin/win32yank (no .exe extension)
  vim.g.clipboard = {
    name = "win32yank-wsl",
    copy = {
      ["+"] = { "win32yank", "-i", "--crlf" },
      ["*"] = { "win32yank", "-i", "--crlf" },
    },
    paste = {
      ["+"] = { "win32yank", "-o", "--lf" },
      ["*"] = { "win32yank", "-o", "--lf" },
    },
    cache_enabled = true,
  }
end
-- macOS / Linux: no override. Neovim picks pbcopy/pbpaste (or xclip, wl-copy) locally and OSC 52 over SSH.
-- A forced OSC 52 paste asks the terminal for its clipboard; Rex never answers, so `p` timed out.


