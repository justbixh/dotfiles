local M = {}
local source = debug.getinfo(1, "S").source:gsub("^@", "")
local directory = source:match("^(.*)/[^/]+$") or "."
local terminal = "com.superlogical.terminal.shell"

local function fail(message)
  error("rexessions: " .. tostring(message), 0)
end

function M.setup(opts)
  opts = opts or {}
  local defaults = { key = "ctrl+a>o", width = 0.8, height = 0.75, preview = 0.55 }
  for name in pairs(opts) do
    if defaults[name] == nil then fail("unknown option: " .. name) end
  end
  local config = {}
  for name, default in pairs(defaults) do
    config[name] = opts[name]
    if config[name] == nil then config[name] = default end
  end
  for _, name in ipairs({ "width", "height", "preview" }) do
    local n = config[name]
    if type(n) ~= "number" or not (n > 0 and n <= 1) or (name == "preview" and n == 1) then
      fail(name .. " must be a fraction between 0 and 1")
    end
  end
  if config.key ~= false and (type(config.key) ~= "string" or config.key == "") then
    fail("key must be a nonempty string or false")
  end
  if directory:sub(1, 1) ~= "/" then
    fail("load init.lua using an absolute path")
  end

  local popups = {}
  rex.action{
    name = "rexessions",
    title = "Rexessions: Switch Session",
    description = "Fuzzy-find a local session with a terminal preview.",
    keywords = "session switch fuzzy fzf preview",
    args = { client_id = "string?" },
    run = function(ctx, args)
      local client_id = (args and args.client_id) or ctx.client_id
      if not ctx.session_id or not client_id then
        fail("open from a Rex session; CLI calls also need client_id=CLIENT and -s SESSION")
      end
      -- A CLI action receives the CLI connection ID, even when rex was given -C.
      local client, client_err = rex.call("client.inspect", { client_id = client_id })
      if not client then fail(client_err) end
      if not client.client.info or client.client.info.kind ~= "app" then
        fail("CLI launches need client_id=CLIENT with the Rex app ID from rex client ls")
      end
      local view, err = rex.session.view{ session_id = ctx.session_id }
      if not view then fail(err) end

      local window
      for _, w in ipairs(view.windows or {}) do
        if not ctx.block_id and w.window_id == view.active_window_id then window = w end
        for _, layer in ipairs(w.layers or {}) do
          for _, block in ipairs(layer.blocks or {}) do
            if block.block_id == ctx.block_id then window = w end
          end
        end
      end
      if not window then fail("the source pane is no longer in a window") end
      local origin = ctx.block_id or window.focused_block_id
      if not origin then fail("no focused pane") end

      local key = client_id .. "/" .. window.window_id
      local previous = popups[key]
      if previous then
        for _, layer in ipairs(window.layers or {}) do
          for _, block in ipairs(layer.blocks or {}) do
            if block.block_id == previous.block_ids[1] then
              local focused, focus_err = rex.session.focus_block{
                session_id = ctx.session_id, block_id = block.block_id,
              }
              if not focused then fail(focus_err) end
              return previous
            end
          end
        end
        popups[key] = nil
      end

      local layer, layer_err = rex.session.new_layer{
        session_id = ctx.session_id,
        window_id = window.window_id,
        bounds = { (1 - config.width) / 2, (1 - config.height) / 2, config.width, config.height },
        focus = true,
        layout = rex.layout.block{
          flavor = terminal,
          label = "rexessions",
          options = {
            command = {
              "/bin/bash", directory .. "/scripts/picker.sh",
              client_id, ctx.session_id, origin,
              tostring(math.max(1, math.min(99, math.floor(config.preview * 100)))),
            },
            exit = { on_completion = true },
          },
        },
      }
      if not layer then fail(layer_err) end
      popups[key] = layer
      return layer
    end,
  }
  if config.key then rex.bind(config.key, "rexessions") end
end

return M
