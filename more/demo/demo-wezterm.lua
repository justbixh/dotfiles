-- demo-only: Bishnu's real wezterm.lua with the startup window at the size measured from his screenshot
local path = os.getenv("HOME") .. "/.config/wezterm/wezterm.lua"
local src = assert(io.open(path)):read("*a")
local n
src, n = src:gsub("set_inner_size%b()", "set_inner_size(1166 * 2, 800 * 2)")
assert(n == 1, "gui-startup sizing not found in wezterm.lua")
return assert(load(src, "@" .. path))()
