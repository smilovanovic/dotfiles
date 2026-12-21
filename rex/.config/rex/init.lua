-- Rex config, migrated from Herdr (~/.config/herdr/config.toml).
-- Herdr's prefix is ctrl+space; prefix+X becomes the sequence ctrl+space>X.

-- Programs that use ctrl+space themselves still receive it when pressed twice.
rex.bind("ctrl+space>ctrl+space", "pane.send_key", { key = "ctrl+space" })

-- Tabs
rex.bind("ctrl+space>c", "client.tab.new")
rex.bind("ctrl+space>shift+c", "session.undo_close") -- reopen last closed
rex.bind("ctrl+space>p", "client.tab.previous")
rex.bind("alt+h", "client.tab.previous")
rex.bind("ctrl+space>n", "client.tab.next")
rex.bind("alt+l", "client.tab.next")
rex.bind("ctrl+space>shift+x", "client.tab.close")
rex.bind("ctrl+space>d", "client.tab.close")

-- Workspaces (Rex sessions)
rex.bind("alt+k", "session.previous")
rex.bind("alt+j", "session.next")

-- Splits
rex.bind("ctrl+space>-", "pane.split", { direction = "down" })
rex.bind("ctrl+space>s", "pane.split", { direction = "down" })  -- stacked, new pane below
rex.bind("ctrl+space>v", "pane.split", { direction = "right" }) -- side by side, new pane right

-- Settings
rex.bind("ctrl+space>,", "client.settings")
rex.bind("ctrl+space>shift+/", "client.key_hints.show")

-- Close the current pane (leader+d closes the tab)
rex.bind("ctrl+space>x", "pane.close")

-- Zoom
rex.bind("ctrl+space>z", "pane.zoom")

-- Pane focus: ctrl+cmd+hjkl
rex.bind("ctrl+cmd+h", "pane.focus", { direction = "left" })
rex.bind("ctrl+cmd+j", "pane.focus", { direction = "down" })
rex.bind("ctrl+cmd+k", "pane.focus", { direction = "up" })
rex.bind("ctrl+cmd+l", "pane.focus", { direction = "right" })

-- Copy mode
rex.bind("ctrl+y", "pane.copy_mode.enter")

-- Copy unwrapped (ported from herdr plugins/open-selection copy-reflow):
-- Y in copy mode yanks the selection, then rewrites the clipboard with
-- terminal hard-wraps joined back into paragraphs (scripts/reflow.py).
-- Nothing is written to disk.
local reflow = os.getenv("HOME") .. "/.config/rex/scripts/reflow.py"
local utf8 = { LANG = "en_US.UTF-8", LC_ALL = "en_US.UTF-8" }

rex.action{
  name = "reflow_clipboard",
  title = "Unwrap Clipboard",
  run = function(ctx, args)
    local r = rex.exec({ "sh", "-c", 'pbpaste | python3 -I "$1" | pbcopy', "sh", reflow },
      { env = utf8, timeout = 5 })
    if not r.ok then error("reflow failed: " .. (r.stderr or "")) end
  end,
}

rex.action{
  name = "copy_unwrapped",
  title = "Copy Selection Unwrapped",
  run = function(ctx, args)
    rex.client.queue("pane.copy_mode.yank")
    rex.client.queue("reflow_clipboard")
  end,
}

rex.bind("copy/shift+y", "copy_unwrapped")  -- Y in copy mode, like tmux

-- Open selection (ported from herdr plugins/open-selection open):
-- O in copy mode opens the selected URL in the browser, or a file or
-- directory with its default app (relative paths resolve against the pane's
-- cwd). Rex only exposes the selection through a yank, so the clipboard's
-- text is saved first and put back afterwards.
local target = os.getenv("HOME") .. "/.config/rex/scripts/target.py"

rex.action{
  name = "open_clipboard_target",
  title = "Open URL or Path from Clipboard",
  run = function(ctx, args)
    local r = rex.exec({ "sh", "-c",
      't=$(pbpaste | python3 -I "$1"); [ -n "$t" ] || { echo "selection is not a URL or an existing path" >&2; exit 1; }; exec open "$t"',
      "sh", target },
      { env = { LANG = utf8.LANG, LC_ALL = utf8.LC_ALL, PANE_CWD = args.cwd or "" }, timeout = 5 })
    if args.saved then
      rex.exec({ "pbcopy" }, { env = utf8, stdin = args.saved, timeout = 5 })
    end
    if not r.ok then error(r.stderr or "open failed") end
  end,
}

rex.action{
  name = "open_selection",
  title = "Open Selected URL or Path",
  run = function(ctx, args)
    local saved = rex.exec({ "pbpaste" }, { env = utf8, timeout = 5 })
    local cwd = ""
    if ctx.session_id and ctx.block_id then
      local p = rex.call("block.method", { session_id = ctx.session_id, block_id = ctx.block_id, method = "pwd" })
      cwd = p and p.pwd or ""
    end
    rex.client.queue("pane.copy_mode.yank")
    rex.client.queue("open_clipboard_target", { cwd = cwd, saved = saved and saved.ok and saved.stdout or nil })
  end,
}

rex.bind("copy/shift+o", "open_selection")  -- O in copy mode
