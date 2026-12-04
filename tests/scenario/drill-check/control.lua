-- Prova delle trivelle: una trivella elettrica per direzione su un giacimento di ferro,
-- con una cassa dove il gioco deposita il minerale. Report (minerale in ogni cassa) e
-- screenshot, anche una sequenza per l'animazione, in script-output/drill-check/.

local D = defines.direction
local drills = {
  {name = "nord", dir = D.north, pos = {0.5, 0.5}, out = {0, -2}},
  {name = "est", dir = D.east, pos = {8.5, 0.5}, out = {2, 0}},
  {name = "sud", dir = D.south, pos = {16.5, 0.5}, out = {0, 2}},
  {name = "ovest", dir = D.west, pos = {24.5, 0.5}, out = {-2, 0}},
}

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-10, -10}, {35, 15}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -10, 35 do for y = -10, 15 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  storage.drills = {}
  for _, d in pairs(drills) do
    for x = -2, 2 do for y = -2, 2 do
      s.create_entity({name = "iron-ore", position = {d.pos[1] + x, d.pos[2] + y}, amount = 5000})
    end end
    local e = s.create_entity({name = "electric-mining-drill", position = d.pos, direction = d.dir, force = "player"})
    local c = s.create_entity({name = "steel-chest", position = {d.pos[1] + d.out[1], d.pos[2] + d.out[2]}, force = "player"})
    storage.drills[#storage.drills + 1] = {name = d.name, drill = e, chest = c}
  end
  -- trivelle a combustibile: una per direzione, piu una specchiata, con carbone
  storage.burners = {}
  local burners = {
    {name = "b-nord", dir = D.north, pos = {1, 9}, out = {-0.35, -1.3}},
    {name = "b-est", dir = D.east, pos = {7, 9}, out = {1.3, -0.35}},
    {name = "b-sud", dir = D.south, pos = {13, 9}, out = {0.35, 1.3}},
    {name = "b-ovest", dir = D.west, pos = {19, 9}, out = {-1.3, 0.35}},
    {name = "b-specchiata", dir = D.north, pos = {25, 9}, out = {0.35, -1.3}, mirror = true},
  }
  for _, d in pairs(burners) do
    for x = -1, 1 do for y = -1, 1 do
      s.create_entity({name = "iron-ore", position = {d.pos[1] + x, d.pos[2] + y}, amount = 5000})
    end end
    local e = s.create_entity({name = "burner-mining-drill", position = d.pos, direction = d.dir, force = "player"})
    if d.mirror then e.mirroring = true end
    e.insert({name = "coal", count = 20})
    local c = s.create_entity({name = "steel-chest", position = {d.pos[1] + d.out[1], d.pos[2] + d.out[2]}, force = "player"})
    storage.burners[#storage.burners + 1] = {name = d.name, drill = e, chest = c}
  end
  s.create_entity({name = "electric-energy-interface", position = {4, 6}, force = "player"})
  for _, x in pairs({4.5, 12.5, 20.5}) do
    s.create_entity({name = "medium-electric-pole", position = {x, 3.5}, force = "player"})
  end
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t == 900 then
    local out = {}
    for _, d in pairs(storage.drills) do
      out[#out + 1] = string.format("%-6s stato=%s  minerale nella cassa: %d", d.name,
        tostring(d.drill.status), d.chest.get_item_count("iron-ore"))
    end
    for _, d in pairs(storage.burners) do
      out[#out + 1] = string.format("%-12s stato=%s specchiata=%s  minerale nella cassa: %d  (cassa in %.1f,%.1f)", d.name,
        tostring(d.drill.status), tostring(d.drill.mirroring), d.chest.get_item_count("iron-ore"), d.chest.position.x, d.chest.position.y)
      game.take_screenshot({surface = game.surfaces[1], position = d.drill.position, resolution = {x = 400, y = 400},
        zoom = 3, daytime = 0, path = "drill-check/" .. d.name .. ".png", show_entity_info = false, force_render = true})
    end
    game.take_screenshot({surface = game.surfaces[1], position = {13, 8.5}, resolution = {x = 1400, y = 400},
      zoom = 1.5, daytime = 0, path = "drill-check/combustibile.png", show_entity_info = false, force_render = true})
    helpers.write_file("drill-check/report.txt", table.concat(out, "\n") .. "\n", false)
    for _, d in pairs(storage.drills) do
      game.take_screenshot({surface = game.surfaces[1], position = d.drill.position, resolution = {x = 500, y = 500},
        zoom = 3, daytime = 0, path = "drill-check/" .. d.name .. ".png", show_entity_info = false, force_render = true})
    end
    game.take_screenshot({surface = game.surfaces[1], position = {12.5, 1}, resolution = {x = 1400, y = 500},
      zoom = 1.5, daytime = 0, path = "drill-check/tutte.png", show_entity_info = false, force_render = true})
  end
  if t >= 901 and t < 941 and (t - 901) % 2 == 0 then
    game.take_screenshot({surface = game.surfaces[1], position = storage.drills[1].drill.position,
      resolution = {x = 400, y = 400}, zoom = 3, daytime = 0,
      path = string.format("drill-check/seq-%02d.png", (t - 901) / 2), show_entity_info = false, force_render = true})
  end
  if t == 950 then helpers.write_file("drill-check/done.txt", "ok") end
end)
