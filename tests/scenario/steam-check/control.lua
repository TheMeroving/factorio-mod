-- Prova della centrale a vapore: pompe d'acqua nelle 4 direzioni sulla riva di un lago e
-- due centrali complete (pompa -> caldaia -> 2 motori), una con i motori in verticale e
-- una in orizzontale, con un carico elettrico. Report (acqua, caldaie, potenza dei motori)
-- e screenshot (anche sequenze per l'animazione) in script-output/steam-check/.

local D = defines.direction

local function pipes(s, list)
  for _, p in pairs(list) do s.create_entity({name = "pipe", position = p, force = "player"}) end
end

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-20, -20}, {40, 30}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -20, 40 do for y = -20, 30 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  -- lago al centro dell'area pompe: caselle x 4..11, y -6..1
  for x = 4, 11 do for y = -6, 1 do tiles[#tiles + 1] = {name = "water", position = {x, y}} end end
  s.set_tiles(tiles)
  storage.pumps, storage.boilers, storage.engines = {}, {}, {}
  -- pompe a sud e a est: solo un tubo
  local function pump(name, dir, pos, pipe_list)
    local e = s.create_entity({name = "offshore-pump", position = pos, direction = dir, force = "player"})
    pipes(s, pipe_list)
    storage.pumps[#storage.pumps + 1] = {name = name, pump = e, pipe = s.find_entity("pipe", pipe_list[#pipe_list])}
  end
  pump("sud", D.south, {8.5, -6.5}, {{8.5, -7.5}, {8.5, -8.5}})
  pump("est", D.east, {3.5, -2.5}, {{2.5, -2.5}, {1.5, -2.5}})
  -- centrale A (motori verticali): pompa nord -> caldaia verso sud -> 2 motori in fila
  pump("nord", D.north, {7.5, 2.5}, {{7.5, 3.5}, {6.5, 3.5}, {6.5, 4.5}, {6.5, 5.5}})
  local ba = s.create_entity({name = "boiler", position = {8.5, 6}, direction = D.south, force = "player"})
  storage.boilers[#storage.boilers + 1] = {name = "A (verso sud)", e = ba}
  for i, y in pairs({9.5, 14.5}) do
    storage.engines[#storage.engines + 1] = {name = "A" .. i .. " verticale",
      e = s.create_entity({name = "steam-engine", position = {8.5, y}, direction = D.north, force = "player"})}
  end
  -- centrale B (motori orizzontali): pompa ovest -> caldaia verso est -> 2 motori
  pump("ovest", D.west, {12.5, -2.5}, {{13.5, -2.5}, {13.5, -3.5}, {14.5, -3.5}})
  local bb = s.create_entity({name = "boiler", position = {15, -1.5}, direction = D.east, force = "player"})
  storage.boilers[#storage.boilers + 1] = {name = "B (verso est)", e = bb}
  for i, x in pairs({18.5, 23.5}) do
    storage.engines[#storage.engines + 1] = {name = "B" .. i .. " orizzontale",
      e = s.create_entity({name = "steam-engine", position = {x, -1.5}, direction = D.east, force = "player"})}
  end
  for _, b in pairs(storage.boilers) do b.e.insert({name = "coal", count = 50}) end
  -- rete e carico
  for _, p in pairs({{10.5, 9.5}, {10.5, 15.5}, {18.5, 0.5}, {14.5, 4.5}, {12.5, 9.5}}) do
    s.create_entity({name = "medium-electric-pole", position = p, force = "player"})
  end
  local load = s.create_entity({name = "electric-energy-interface", position = {14, 7}, force = "player"})
  load.power_production = 0
  load.power_usage = 6e6 / 60
  load.electric_buffer_size = 6e6
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

local function shot(path, pos, res, zoom, daytime)
  game.take_screenshot({surface = game.surfaces[1], position = pos, resolution = res, zoom = zoom,
    daytime = daytime or 0, path = "steam-check/" .. path, show_entity_info = false, force_render = true})
end

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t == 600 then
    local out = {}
    -- di notte: fuoco della caldaia (layer glow) e luci
    shot("notte-A.png", {8.5, 6}, {x = 500, y = 400}, 3, 0.5)
    shot("notte-B.png", {15, -1.5}, {x = 500, y = 500}, 3, 0.5)
    for _, p in pairs(storage.pumps) do
      local amount = 0
      if p.pipe and p.pipe.valid then
        for _, v in pairs(p.pipe.get_fluid_contents()) do amount = amount + v end
      end
      out[#out + 1] = string.format("pompa %-6s stato=%s  fluido nel tubo: %.0f", p.name, tostring(p.pump.status), amount)
    end
    for _, b in pairs(storage.boilers) do
      out[#out + 1] = string.format("caldaia %-14s stato=%s  carbone=%d", b.name, tostring(b.e.status), b.e.get_item_count("coal"))
    end
    for _, g in pairs(storage.engines) do
      out[#out + 1] = string.format("motore %-14s stato=%s  potenza=%.0f kW", g.name, tostring(g.e.status),
        g.e.energy_generated_last_tick * 60 / 1000)
    end
    helpers.write_file("steam-check/report.txt", table.concat(out, "\n") .. "\n", false)
    shot("tutto.png", {12, 4}, {x = 1400, y = 1100}, 1.5)
    shot("centrale-A.png", {8.5, 9}, {x = 600, y = 900}, 2.5)
    shot("centrale-B.png", {18, -1.5}, {x = 1100, y = 500}, 2.5)
    -- di notte: fuoco della caldaia (layer glow) e luci
    shot("notte-A.png", {8.5, 6}, {x = 500, y = 400}, 3, 0.5)
    shot("notte-B.png", {15, -1.5}, {x = 500, y = 500}, 3, 0.5)
    for _, p in pairs(storage.pumps) do
      shot("pompa-" .. p.name .. ".png", p.pump.position, {x = 400, y = 400}, 4)
    end
  end
  if t > 600 and t <= 640 and t % 2 == 0 then
    shot(string.format("seq-A-%02d.png", (t - 600) / 2), {8.5, 9.5}, {x = 400, y = 520}, 3)
    shot(string.format("seq-B-%02d.png", (t - 600) / 2), {18.5, -1.5}, {x = 560, y = 380}, 3)
  end
  if t == 660 then helpers.write_file("steam-check/done.txt", "ok") end
end)
