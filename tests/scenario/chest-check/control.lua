-- Prova dei moduli di stoccaggio (casse) e del magazzino 3x3: le tre varianti affiancate, un blocco 3x3 misto
-- per vedere come si accostano, e una linea nastro -> inserter -> cassa -> inserter -> cassa
-- per ogni variante (la capacita resta vanilla). Report e screenshot in
-- script-output/chest-check/.

local D = defines.direction
local NAMES = {"wooden-chest", "iron-chest", "steel-chest"}

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-10, -10}, {20, 20}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -10, 20 do for y = -10, 20 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  s.set_tiles(tiles)
  s.create_entity({name = "electric-energy-interface", position = {-4, 4}, force = "player"})
  storage.lines = {}
  -- singole, una casella di spazio fra l'una e l'altra
  for i, n in pairs(NAMES) do
    s.create_entity({name = n, position = {i * 2 - 2 + 0.5, -3.5}, force = "player"})
  end
  -- blocco 3x3 misto
  for x = 0, 2 do for y = 0, 2 do
    s.create_entity({name = NAMES[(x + y) % 3 + 1], position = {8 + x + 0.5, -4 + y + 0.5}, force = "player"})
  end end
  -- linee: nastro (x=0) -> inserter -> cassa -> inserter -> cassa, verso est
  for i, n in pairs(NAMES) do
    local y = i * 2 + 0.5
    local belt = s.create_entity({name = "transport-belt", position = {0.5, y}, direction = D.north, force = "player"})
    s.create_entity({name = "inserter", position = {1.5, y}, direction = D.west, force = "player"})
    local a = s.create_entity({name = n, position = {2.5, y}, force = "player"})
    s.create_entity({name = "inserter", position = {3.5, y}, direction = D.west, force = "player"})
    local b = s.create_entity({name = n, position = {4.5, y}, force = "player"})
    storage.lines[#storage.lines + 1] = {name = n, belt = belt, a = a, b = b}
  end
  -- magazzino 3x3: nastro -> inserter -> magazzino -> inserter -> cassa d'acciaio
  do
    local y = 4.5
    local belt = s.create_entity({name = "transport-belt", position = {11.5, y}, direction = D.north, force = "player"})
    s.create_entity({name = "inserter", position = {12.5, y}, direction = D.west, force = "player"})
    local a = s.create_entity({name = "warehouse", position = {14.5, y}, force = "player"})
    s.create_entity({name = "inserter", position = {16.5, y}, direction = D.west, force = "player"})
    local b = s.create_entity({name = "steel-chest", position = {17.5, y}, force = "player"})
    storage.lines[#storage.lines + 1] = {name = "warehouse", belt = belt, a = a, b = b}
    storage.warehouse = a
    s.create_entity({name = "medium-electric-pole", position = {10.5, 3.5}, force = "player"})
    s.create_entity({name = "medium-electric-pole", position = {16.5, 2.5}, force = "player"})
  end
  -- palo per alimentare gli inserter
  s.create_entity({name = "medium-electric-pole", position = {-1.5, 3.5}, force = "player"})
  s.create_entity({name = "medium-electric-pole", position = {2.5, 3.5}, force = "player"})
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t < 300 and t % 10 == 0 then
    for _, l in pairs(storage.lines) do
      pcall(function() l.belt.get_transport_line(1).insert_at_back({name = "iron-plate", count = 1}) end)
    end
  end
  if t == 600 then
    local out = {}
    for _, l in pairs(storage.lines) do
      local inv = l.a.get_inventory(defines.inventory.chest)
      out[#out + 1] = string.format("%-13s slot=%d  prima=%d  seconda=%d", l.name, #inv,
        l.a.get_item_count("iron-plate"), l.b.get_item_count("iron-plate"))
    end
    helpers.write_file("chest-check/report.txt", table.concat(out, "\n") .. "\n", false)
    local shots = {
      {"tutte-z2", {6, 0.5}, 2, {900, 700}},
      {"singole-z4", {2.5, -3.5}, 4, {900, 400}},
      {"blocco-z4", {9.5, -2.5}, 4, {700, 700}},
      {"linee-z4", {2.5, 4.5}, 4, {900, 800}},
      {"magazzino-z4", {14.5, 4.5}, 4, {900, 700}},
      {"magazzino-z2", {13, 3}, 2, {900, 600}},
    }
    for _, sh in pairs(shots) do
      game.take_screenshot({surface = game.surfaces[1], position = sh[2], resolution = {x = sh[4][1], y = sh[4][2]},
        zoom = sh[3], daytime = 0, path = "chest-check/" .. sh[1] .. ".png", show_entity_info = false, force_render = true})
    end
  end
  if t == 620 then helpers.write_file("chest-check/done.txt", "ok") end
end)
