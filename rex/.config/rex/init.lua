-- Migrated from tmux.

-- prefix + r enters resize mode: h/j/k/l resize, Esc/Enter exits
rex.mode("resize", { exclusive = true })
rex.bind("ctrl+b>r", "client.mode.enter", { name = "resize" })
rex.bind("resize/h", "pane.resize", { amount = 5, direction = "left" })
rex.bind("resize/j", "pane.resize", { amount = 5, direction = "down" })
rex.bind("resize/k", "pane.resize", { amount = 5, direction = "up" })
rex.bind("resize/l", "pane.resize", { amount = 5, direction = "right" })
rex.bind("resize/escape", "client.mode.exit")
rex.bind("resize/enter", "client.mode.exit")

-- tmux
rex.bind("ctrl+b>ctrl+b", "pane.send_key", { key = "ctrl+b" })
rex.bind("ctrl+b>v", "pane.split.right")
rex.bind("ctrl+b>-", "pane.split.down")
rex.bind("ctrl+b>c", "client.tab.new")
rex.bind("ctrl+b>n", "client.tab.next")
rex.bind("ctrl+b>p", "client.tab.previous")
rex.bind("ctrl+b>h", "pane.focus", { direction = "left" })
rex.bind("ctrl+b>j", "pane.focus", { direction = "down" })
rex.bind("ctrl+b>k", "pane.focus", { direction = "up" })
rex.bind("ctrl+b>l", "pane.focus", { direction = "right" })

-- Ctrl+h/j/k/l moves between panes, but passes the key to (n)vim, fzf and atuin (like vim-tmux-navigator)
rex.action{
  name  = "navigate",
  title = "Move to Pane or Vim Split",
  args  = { direction = "string" },
  repeats = true,
  run   = function(ctx, args)
    local keys = { left = "ctrl+h", down = "ctrl+j", up = "ctrl+k", right = "ctrl+l" }
    local p = rex.call("com.superlogical.terminal.process", { session_id = ctx.session_id, block_id = ctx.block_id, args = {} })
    local pass = false
    -- vim-tmux-navigator's own check and pattern (@vim_navigator_pattern in tmux.conf): any vim, fzf or atuin process on the pane's tty (Rex's foreground misses fzf run from a shell function or script)
    if p and p.child then
      pass = rex.exec{ "sh", "-c", [[ps -o state= -o comm= -t "$(ps -o tty= -p "$1")" | grep -iqE '^[^TXZ ]+ +(\S+/)?g?\.?(view|l?n?vim?x?|fzf|atuin)(diff)?(-wrapped)?$']],
        "sh", string.format("%d", p.child.pid) }.ok
    end
    -- floating layers are tmux popups: the key belongs to the program (lazygit, the scratch shell)
    local view = not pass and rex.session.view{}
    for _, w in ipairs(view and view.windows or {}) do
      for _, l in ipairs(w.layers) do
        for _, b in ipairs(l.blocks) do
          if l.kind == "floating" and b.block_id == ctx.block_id then pass = true end
        end
      end
    end
    if pass then
      rex.client.queue("pane.send_key", { key = keys[args.direction] })
    else
      rex.client.queue("pane.focus", { direction = args.direction })
    end
  end,
}
rex.bind("ctrl+h", "navigate", { direction = "left" })
rex.bind("ctrl+j", "navigate", { direction = "down" })
rex.bind("ctrl+k", "navigate", { direction = "up" })
rex.bind("ctrl+l", "navigate", { direction = "right" })
rex.bind("ctrl+b>shift+h", "pane.move.left")
rex.bind("ctrl+b>shift+j", "pane.move.down")
rex.bind("ctrl+b>shift+k", "pane.move.up")
rex.bind("ctrl+b>shift+l", "pane.move.right")
rex.bind("alt+1", "client.tab.goto", { index = 1 })
rex.bind("alt+2", "client.tab.goto", { index = 2 })
rex.bind("alt+3", "client.tab.goto", { index = 3 })
rex.bind("alt+4", "client.tab.goto", { index = 4 })
rex.bind("alt+5", "client.tab.goto", { index = 5 })
rex.bind("alt+6", "client.tab.goto", { index = 6 })
rex.bind("alt+7", "client.tab.goto", { index = 7 })
rex.bind("alt+8", "client.tab.goto", { index = 8 })
rex.bind("alt+9", "client.tab.goto", { index = 9 })
rex.bind("ctrl+b>shift+r", "client.config.reload")
rex.bind("cmd+x", "pane.paste")
rex.bind("ctrl+b>s", "sessions")
rex.bind("ctrl+b>[", "pane.copy_mode.enter")
rex.bind("ctrl+b>z", "pane.zoom")
rex.bind("ctrl+b>,", "client.tab.rename")

-- prefix + g: lazygit in an 80% floating layer, started in the focused pane's directory
rex.action{
  name  = "lazygit",
  title = "Open Lazygit",
  run   = function(ctx)
    local p = rex.call("com.superlogical.terminal.process", { session_id = ctx.session_id, block_id = ctx.block_id, args = {} })
    local cwd = p and p.foreground and p.foreground.cwd
    local _, err = rex.session.new_layer{
      bounds = { 0.1, 0.1, 0.8, 0.8 },
      focus  = true,
      layout = rex.layout.block{
        flavor  = "com.superlogical.terminal.shell",
        options = { command = { "lazygit" }, cwd = cwd },
      },
    }
    if err ~= nil then error(err, 0) end
  end,
}
rex.bind("ctrl+b>g", "lazygit")

-- prefix + `: scratch shell, 70% x 60% floating layer; creates, minimizes or restores it like floax
rex.action{
  name  = "scratch",
  title = "Toggle Scratch Shell",
  run   = function(ctx)
    local view, verr = rex.session.view{}
    if verr ~= nil then error(verr, 0) end
    local win, layer
    for _, w in ipairs(view.windows) do
      for _, l in ipairs(w.layers) do
        for _, b in ipairs(l.blocks) do
          if b.block_id == ctx.block_id then win = w end
          if l.kind == "floating" and b.label == "scratch" then layer = l end
        end
      end
      if win then break end
      layer = nil
    end
    if win == nil then return end
    if layer == nil then
      local p = rex.call("com.superlogical.terminal.process", { session_id = ctx.session_id, block_id = ctx.block_id, args = {} })
      local _, err = rex.session.new_layer{
        window_id = win.window_id,
        bounds    = { 0.15, 0.2, 0.7, 0.6 },
        focus     = true,
        layout    = rex.layout.block{
          flavor  = "com.superlogical.terminal.shell",
          label   = "scratch",
          -- interactive, non-login zsh: no "Last login" line and no .zlogin logo
          options = { command = { "/bin/zsh", "-i" }, cwd = p and p.foreground and p.foreground.cwd },
        },
      }
      if err ~= nil then error(err, 0) end
      return
    end
    local focused = false
    for _, b in ipairs(layer.blocks) do
      if b.block_id == win.focused_block_id then focused = true end
    end
    local minimize = layer.state ~= "minimized" and focused
    local _, err = rex.session.set_layer_state{
      layer_id = layer.layer_id,
      state    = minimize and "minimized" or "normal",
      focus    = not minimize,
    }
    if err ~= nil then error(err, 0) end
  end,
}
rex.bind("ctrl+b>`", "scratch")

-- prefix + s: session picker in a small centered floating layer (switching needs Remote Control on in Rex Settings)
rex.action{
  name  = "sessions",
  title = "Switch Session",
  run   = function()
    local _, err = rex.session.new_layer{
      bounds = { 0.3, 0.25, 0.4, 0.5 },
      focus  = true,
      layout = rex.layout.block{
        flavor  = "com.superlogical.terminal.shell",
        label   = "sessions",
        options = {
          command = { "/bin/bash", os.getenv("HOME") .. "/.config/rex/bin/rex-sessions" },
          exit    = { on_completion = true },
        },
      },
    }
    if err ~= nil then error(err, 0) end
  end,
}
