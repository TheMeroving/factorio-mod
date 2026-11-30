-- Scenario di prova visiva: piazza le entita, le fa lavorare e scatta screenshot
-- in script-output/visual-check/. Scrive visual-check/done.txt alla fine.

local CENTER = {x = 0.5, y = 2}

local function setup(surface)
  surface.always_day = false
  surface.freeze_daytime = true
  surface.daytime = 0
  local area = {{-20, -15}, {30, 15}}
  for _, e in pairs(surface.find_entities_filtered({area = area})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -20, 30 do for y = -15, 15 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  surface.set_tiles(tiles)

  local force = game.forces.player
  local eei = surface.create_entity({name = "electric-energy-interface", position = {-9, 0}, force = force})
  eei.power_production = 1e9
  eei.electric_buffer_size = 1e9
  -- tre assembler al lavoro, uno spento a destra
  local positions = {{-4.5, -0.5}, {-0.5, -0.5}, {3.5, -0.5}}
  for i, p in pairs(positions) do
    local am = surface.create_entity({name = "assembling-machine-1", position = p, force = force})
    am.set_recipe("iron-gear-wheel")
    am.insert({name = "iron-plate", count = 200})
  end
  for x = -8, 2, 4 do
    surface.create_entity({name = "small-electric-pole", position = {x + 0.5, 1.5}, force = force})
  end
  surface.create_entity({name = "assembling-machine-1", position = {8.5, -0.5}, force = force})
  -- fornaci: tre accese (carbone + minerale), una spenta
  for i, x in pairs({-7, -4, -1, 3}) do
    local f = surface.create_entity({name = "stone-furnace", position = {x, 7}, force = force})
    if i <= 3 then
      f.insert({name = "coal", count = 50})
      f.insert({name = "iron-ore", count = 50})
    end
  end
  -- inserter nelle 4 direzioni: cassa piena dal lato di presa, vuota dal lato di rilascio
  local dirs = {defines.direction.north, defines.direction.east, defines.direction.south, defines.direction.west}
  for i, d in pairs(dirs) do
    local pos = {x = 7.5 + (i - 1) * 4, y = 5.5}
    local ins = surface.create_entity({name = "inserter", position = pos, direction = d, force = force})
    local src = surface.create_entity({name = "iron-chest", position = ins.pickup_position, force = force})
    src.insert({name = "iron-plate", count = 500})
    surface.create_entity({name = "iron-chest", position = ins.drop_position, force = force})
    helpers.write_file("visual-check/inserters.txt", string.format(
      "direzione %d: presa (%.1f, %.1f), rilascio (%.1f, %.1f) rispetto al centro\n", d,
      ins.pickup_position.x - pos.x, ins.pickup_position.y - pos.y,
      ins.drop_position.x - pos.x, ins.drop_position.y - pos.y), true)
  end
  -- pali tra gli inserter (raggio di alimentazione 2,5: devono stare a meno di 2,5
  -- caselle dagli inserter, altrimenti restano fermi)
  for x = 9.5, 21.5, 4 do
    surface.create_entity({name = "small-electric-pole", position = {x, 5.5}, force = force})
  end
  local eei2 = surface.create_entity({name = "electric-energy-interface", position = {25, 9}, force = force})
  eei2.power_production = 1e9
  eei2.electric_buffer_size = 1e9
  surface.create_entity({name = "small-electric-pole", position = {23.5, 8.5}, force = force})
  storage.inserters_ok = true
  -- nastri: anello chiuso con 4 curve (piastre che girano) e 4 tratti aperti con capi
  local D = defines.direction
  local function belt(x, y, d) return surface.create_entity({name = "transport-belt",
    position = {x + 0.5, y + 0.5}, direction = d, force = force}) end
  local loop = {}
  for x = 11, 16 do loop[#loop + 1] = belt(x, -11, D.east) end
  for y = -11, -8 do loop[#loop + 1] = belt(17, y, D.south) end
  for x = 17, 12, -1 do loop[#loop + 1] = belt(x, -7, D.west) end
  for y = -7, -10, -1 do loop[#loop + 1] = belt(11, y, D.north) end
  for i, b in pairs(loop) do
    if i % 2 == 0 then
      for line = 1, 2 do
        pcall(function() b.get_transport_line(line).insert_at_back({name = "iron-plate", count = 1}) end)
      end
    end
  end
  -- secondo anello, antiorario: usa le altre 4 curve
  local loop2 = {}
  for x = 11, 17 do loop2[#loop2 + 1] = belt(x, -4, D.west) end
  for y = -4, -1 do loop2[#loop2 + 1] = belt(10, y, D.south) end
  for x = 10, 16 do loop2[#loop2 + 1] = belt(x, 0, D.east) end
  for y = 0, -3, -1 do loop2[#loop2 + 1] = belt(17, y, D.north) end
  for i, b in pairs(loop2) do
    if i % 2 == 0 then
      for line = 1, 2 do
        pcall(function() b.get_transport_line(line).insert_at_back({name = "iron-plate", count = 1}) end)
      end
    end
  end
  for x = 20, 23 do belt(x, -12, D.east) end
  for x = 20, 23 do belt(x, -9, D.west) end
  for y = -12, -9 do belt(25, y, D.north) end
  for y = -12, -9 do belt(27, y, D.south) end
  -- contesto vanilla: cassa, inserter, nastro
  surface.create_entity({name = "iron-chest", position = {-4.5, 3.5}, force = force})
  surface.create_entity({name = "inserter", position = {-3.5, 3.5}, force = force, direction = defines.direction.east})
  for x = -2, 6 do
    surface.create_entity({name = "transport-belt", position = {x + 0.5, 3.5}, force = force, direction = defines.direction.east})
  end
end

local function shot(name, zoom, daytime, tick)
  game.take_screenshot({
    surface = game.surfaces[1], position = CENTER, resolution = {x = 1600, y = 900},
    zoom = zoom, daytime = daytime, path = "visual-check/" .. name .. ".png",
    show_entity_info = false, anti_alias = false, force_render = true,
  })
end

script.on_event(defines.events.on_player_created, function(e)
  setup(game.surfaces[1])
  storage.start = game.tick
end)

script.on_event(defines.events.on_tick, function()
  if not storage.start then return end
  local t = game.tick - storage.start
  if t == 300 then shot("day-zoom2-a", 2, 0) end
  if t == 304 then shot("day-zoom2-b", 2, 0) end
  if t == 308 then shot("day-zoom2-c", 2, 0) end
  if t == 322 then shot("day-zoom1", 1, 0) end
  if t == 324 then shot("night-zoom2", 2, 0.5) end
  for k, tk in pairs({326, 331, 336, 341}) do
    if t == tk then
      game.take_screenshot({surface = game.surfaces[1], position = {x = 13.5, y = 5.5},
        resolution = {x = 1200, y = 500}, zoom = 2, daytime = 0,
        path = "visual-check/inserters-" .. k .. ".png", show_entity_info = false,
        anti_alias = false, force_render = true})
    end
  end
  -- Icone: inventario aperto (tasto E), ricette sbloccate, barra rapida.
  if t == 344 then
    local p = game.get_player(1)
    for _, name in pairs({"assembling-machine-1", "stone-furnace", "inserter"}) do
      p.insert({name = name, count = 20})
      p.force.recipes[name].enabled = true
    end
    -- In 2.1 la firma e (pagina, slot, oggetto); pcall per non fermare lo scenario
    -- se cambia ancora: l'errore finisce nel resoconto.
    for i, name in pairs({"assembling-machine-1", "stone-furnace", "inserter"}) do
      local ok, err = pcall(p.set_quick_bar_slot, 1, i, name)
      if not ok then helpers.write_file("visual-check/errors.txt", tostring(err) .. "\n", true) end
    end
    p.opened = defines.gui_type.controller
  end
  if t == 348 then
    game.take_screenshot({player = game.get_player(1), show_gui = true,
      resolution = {x = 1920, y = 1080}, path = "visual-check/gui-inventory.png",
      force_render = true})
  end
  -- Sequenza per la GIF degli inserter: uno scatto ogni 2 tick per 2 secondi.
  if t >= 370 and t < 490 and (t - 370) % 2 == 0 then
    game.take_screenshot({surface = game.surfaces[1], position = {x = 13.5, y = 5.6},
      resolution = {x = 1040, y = 260}, zoom = 2, daytime = 0,
      path = string.format("visual-check/seq/ins-%03d.png", (t - 370) / 2),
      show_entity_info = false, anti_alias = true, force_render = true})
  end
  if t >= 500 and t < 560 then
    game.take_screenshot({surface = game.surfaces[1], position = {x = 19, y = -9.5},
      resolution = {x = 1200, y = 400}, zoom = 2, daytime = 0,
      path = string.format("visual-check/belt/belt-%03d.png", t - 500),
      show_entity_info = false, anti_alias = true, force_render = true})
  end
  if t == 562 or t == 566 then
    game.take_screenshot({surface = game.surfaces[1], position = {x = 14, y = t == 562 and -7.5 or -2},
      resolution = {x = 1024, y = 1024}, zoom = 3, daytime = 0,
      path = "visual-check/loops-" .. t .. ".png", show_entity_info = false,
      anti_alias = false, force_render = true})
  end
  if t == 568 then
    game.take_screenshot({surface = game.surfaces[1], position = {x = 24, y = -10.5},
      resolution = {x = 1024, y = 512}, zoom = 3, daytime = 0,
      path = "visual-check/caps.png", show_entity_info = false,
      anti_alias = false, force_render = true})
  end
  if t == 570 then helpers.write_file("visual-check/done.txt", "ok") end
end)
