-- Move to the nvim split in a direction, or past the last split to the tmux / Rex pane.
-- Floats attached to a window (the Snacks explorer list) are measured from that window,
-- since nvim's own lookup from a float can jump the wrong way.
local function nav(dir, key)
  return function()
    local start = vim.api.nvim_get_current_win()
    local from = start
    local cfg = vim.api.nvim_win_get_config(start)
    if cfg.relative == "win" and cfg.win and vim.api.nvim_win_is_valid(cfg.win) then
      from = cfg.win
    end
    local target = vim.api.nvim_win_call(from, function()
      return vim.fn.win_getid(vim.fn.winnr(key))
    end)
    if target ~= from then
      return vim.api.nvim_set_current_win(target)
    end
    if vim.env.TMUX then
      local flag = { h = "-L", j = "-D", k = "-U", l = "-R" }
      pcall(vim.fn.jobstart, { "tmux", "select-pane", "-t", vim.env.TMUX_PANE or "", flag[key] })
    elseif vim.env.REX_BLOCK then
      pcall(vim.fn.jobstart, { "rex", "focus", dir })
    end
  end
end

return {
  "christoomey/vim-tmux-navigator",
  cmd = { "TmuxNavigateLeft", "TmuxNavigateDown", "TmuxNavigateUp", "TmuxNavigateRight" },
  -- the plugin's own mappings would replace the ones below when it loads
  init = function() vim.g.tmux_navigator_no_mappings = 1 end,
  keys = {
    { "<C-h>", nav("left", "h") },
    { "<C-j>", nav("down", "j") },
    { "<C-k>", nav("up", "k") },
    { "<C-l>", nav("right", "l") },
  },
}
