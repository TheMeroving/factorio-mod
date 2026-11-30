-- Scenario di prova: verifica via API cosa funziona con il controller god.
-- Scrive il resoconto in script-output/god-check.txt.

local lines = {}
local function check(label, fn)
  local ok, result = pcall(fn)
  lines[#lines + 1] = string.format("%-34s %s", label, ok and tostring(result) or ("ERRORE: " .. tostring(result)))
end

local function run(player)
  local s = player.surface
  check("controller", function()
    for k, v in pairs(defines.controllers) do if v == player.controller_type then return k end end
  end)
  check("ha un personaggio", function() return player.character ~= nil end)
  check("inventario principale", function() local i = player.get_main_inventory(); return i and (#i .. " caselle") or "nessuno" end)
  check("inserimento oggetti", function()
    return player.insert({name = "iron-plate", count = 100}) + player.insert({name = "stone-furnace", count = 5})
  end)
  check("crafting manuale (ingranaggi)", function()
    return player.begin_crafting({recipe = "iron-gear-wheel", count = 2}) .. " avviati, coda=" .. player.crafting_queue_size
  end)
  check("piazzamento da cursore", function()
    player.cursor_stack.set_stack({name = "stone-furnace", count = 1})
    local pos = {x = player.position.x + 5, y = player.position.y}
    if not player.can_build_from_cursor({position = pos}) then return "can_build=false" end
    player.build_from_cursor({position = pos})
    return #s.find_entities_filtered({name = "stone-furnace", position = pos, radius = 2}) .. " fornaci piazzate"
  end)
  check("estrazione (roccia piazzata)", function()
    local rock = s.create_entity({name = "big-rock", position = {player.position.x - 6, player.position.y}})
    return tostring(player.mine_entity(rock, false))
  end)
  check("estrazione (minerale)", function()
    local ore = s.create_entity({name = "iron-ore", position = {player.position.x, player.position.y + 6}, amount = 50})
    return tostring(player.mine_entity(ore, false))
  end)
  check("stack annulla/ripeti", function() return player.undo_redo_stack ~= nil end)
  check("blueprint nel cursore", function()
    player.cursor_stack.set_stack({name = "blueprint"})
    return player.cursor_stack.valid_for_read and player.cursor_stack.is_blueprint
  end)
  check("pianificatore di demolizione", function()
    player.cursor_stack.set_stack({name = "deconstruction-planner"})
    return player.cursor_stack.is_deconstruction_item
  end)
  check("nemici sulla superficie", function()
    return #s.find_entities_filtered({force = "enemy"})
  end)
  helpers.write_file("god-check.txt", table.concat(lines, "\n") .. "\n", false)
end

script.on_event(defines.events.on_player_created, function(e)
  -- Un tick dopo, cosi il mod ha gia passato il giocatore al controller god.
  storage.pending = e.player_index
end)

script.on_event(defines.events.on_tick, function()
  if storage.pending then
    local p = game.get_player(storage.pending); storage.pending = nil
    run(p)
    -- secondo controllo dopo 2 secondi: il crafting e finito?
    storage.later = game.tick + 120
  elseif storage.later and game.tick >= storage.later then
    local p = game.get_player(1); storage.later = nil
    helpers.write_file("god-check.txt", string.format("%-34s %s\n", "ingranaggi dopo 2 s", p.get_item_count("iron-gear-wheel")), true)
    helpers.write_file("god-check.done", "ok", false)
  end
end)
