local root = assert(arg[1], "pass the absolute project directory")
local plugin = dofile(root .. "/init.lua")
local action, binding, created, focused, view
local checks = 0
local function check(value, message)
  assert(value, message)
  checks = checks + 1
end
local function rejects(fn, message)
  local ok, err = pcall(fn)
  check(not ok and tostring(err):find(message, 1, true), tostring(err))
end
local function reset()
  created, focused, binding = {}, {}, nil
  view = {
    active_window_id = "window:one",
    windows = {{
      window_id = "window:one", focused_block_id = "block:source",
      layers = {{ kind = "tiled", blocks = {{ block_id = "block:source" }} }},
    }},
  }
  rex = {
    action = function(a) action = a end,
    bind = function(key, name) binding = { key, name } end,
    layout = { block = function(b) return { block = b } end },
    call = function(method, args)
      check(method == "client.inspect", "only inspect the intended client")
      return { client = { info = { kind = args.client_id == "client:cli" and "cli" or "app" } } }
    end,
    session = {
      view = function(args)
        check(args.session_id == "session:source", "must scope the source session")
        return view
      end,
      new_layer = function(args)
        created[#created + 1] = args
        local id = "block:popup" .. #created
        view.windows[1].layers[#view.windows[1].layers + 1] = {
          kind = "floating", blocks = {{ block_id = id }},
        }
        return { layer_id = "layer:popup", block_ids = { id } }
      end,
      focus_block = function(args)
        focused[#focused + 1] = args.block_id
        return { revision = 1 }
      end,
    },
  }
end
local ctx = { session_id = "session:source", client_id = "client:one", block_id = "block:source" }

reset()
plugin.setup()
check(#created == 0, "setup must not open anything")
check(binding[1] == "ctrl+a>o" and binding[2] == "rexessions", "default binding")
check(action.name == "rexessions", "action name")
local layer = action.run(ctx)
local request = created[1]
check(request.session_id == ctx.session_id and request.window_id == "window:one", "explicit target")
check(request.focus == true and request.layout.block.options.exit.on_completion, "focus and cleanup")
check(math.abs(request.bounds[1] - 0.1) < 0.0001 and request.bounds[3] == 0.8, "centered width")
local cmd = request.layout.block.options.command
check(cmd[1] == "/bin/bash" and cmd[2] == root .. "/scripts/picker.sh", "argv, not a shell string")
check(cmd[3] == ctx.client_id and cmd[4] == ctx.session_id and cmd[5] == ctx.block_id, "preserve origin")
check(cmd[6] == "55", "preview ratio")
check(layer.block_ids[1] == "block:popup1", "return created IDs")

ctx.block_id = "block:popup1"
action.run(ctx)
check(#created == 1 and focused[1] == "block:popup1", "repeated launch must reuse the popup")
view.windows[1].layers[2] = nil
ctx.block_id = "block:source"
action.run(ctx)
check(#created == 2, "closed popup must not prevent reopening")

reset()
plugin.setup({ key = false, width = 0.6, height = 0.5, preview = 0.4 })
check(binding == nil, "key=false must bind nothing")
action.run({ session_id = ctx.session_id, client_id = ctx.client_id })
check(created[1].layout.block.options.command[5] == "block:source", "CLI falls back to focused block")
check(created[1].bounds[4] == 0.5, "custom height")
rejects(function()
  action.run({ session_id = ctx.session_id, client_id = "client:cli" })
end, "CLI launches need client_id=CLIENT")
reset()
plugin.setup({ key = false })
action.run({ session_id = ctx.session_id, client_id = "client:cli" }, { client_id = "client:app" })
check(created[1].layout.block.options.command[3] == "client:app", "explicit CLI client reaches the picker")
rejects(function() action.run({ session_id = ctx.session_id }) end, "CLI calls also need")
rejects(function() action.run({ session_id = ctx.session_id, client_id = ctx.client_id, block_id = "gone" }) end, "no longer")
rex.session.new_layer = function() return nil, "server refused" end
view.windows[1].layers[2] = nil
rejects(function() action.run(ctx) end, "server refused")

for _, opts in ipairs({
  { width = 0 }, { height = 2 }, { preview = 1 }, { preview = -1 }, { width = 0/0 },
  { key = "" }, { key = 2 }, { unknown = true },
}) do
  rejects(function() plugin.setup(opts) end, "rexessions:")
end
print("Lua: " .. checks .. " checks passed")
