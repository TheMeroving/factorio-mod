-- Prova del serbatoio: due orientamenti con un tubo su ogni collegamento, livelli diversi
-- (vuoto, meta, pieno) e fluidi diversi per l'indicatore di livello. Report e screenshot
-- in script-output/tank-check/.

local D = defines.direction

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-20, -20}, {40, 30}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -20, 40 do for y = -20, 30 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  storage.tanks = {}
  local function tank(name, pos, dir, pipes, fluid, amount)
    local t = s.create_entity({name = "storage-tank", position = pos, direction = dir, force = "player"})
    for _, p in pairs(pipes) do
      s.create_entity({name = "pipe", position = {pos[1] + p[1], pos[2] + p[2]}, force = "player"})
    end
    if fluid then t.insert_fluid({name = fluid, amount = amount}) end
    storage.tanks[#storage.tanks + 1] = {name = name, e = t}
  end
  -- nord: collegamenti in (-1,-1) verso nord e ovest, (1,1) verso est e sud
  local north_pipes = {{-1, -2}, {-1, -3}, {-2, -1}, {-3, -1}, {2, 1}, {3, 1}, {1, 2}, {1, 3}}
  -- est: (1,-1) verso nord e est, (-1,1) verso sud e ovest
  local east_pipes = {{1, -2}, {1, -3}, {2, -1}, {3, -1}, {-1, 2}, {-1, 3}, {-2, 1}, {-3, 1}}
  tank("nord vuoto", {0.5, 0.5}, D.north, north_pipes)
  tank("est meta acqua", {9.5, 0.5}, D.east, east_pipes, "water", 12500)
  tank("nord pieno petrolio", {0.5, 9.5}, D.north, {}, "crude-oil", 25000)
  tank("est vapore", {9.5, 9.5}, D.east, {}, "steam", 15000)
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

local function shot(path, pos, res, zoom, daytime)
  game.take_screenshot({surface = game.surfaces[1], position = pos, resolution = res, zoom = zoom,
    daytime = daytime or 0, path = "tank-check/" .. path, show_entity_info = false, force_render = true})
end

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t == 120 then
    local out = {}
    for _, k in pairs(storage.tanks) do
      local f = k.e.get_fluid_contents()
      local txt = ""
      for n, v in pairs(f) do txt = txt .. n .. "=" .. math.floor(v) .. " " end
      out[#out + 1] = string.format("%-22s %s", k.name, txt)
    end
    helpers.write_file("tank-check/report.txt", table.concat(out, "\n") .. "\n", false)
    shot("tutto.png", {5, 5}, {x = 1300, y = 1100}, 2)
    shot("nord.png", {0.5, 0.5}, {x = 700, y = 700}, 3)
    shot("est.png", {9.5, 0.5}, {x = 700, y = 700}, 3)
    shot("livelli.png", {5, 9.5}, {x = 1100, y = 500}, 3)
    shot("lontano.png", {5, 5}, {x = 700, y = 600}, 1)
  end
  if t == 140 then helpers.write_file("tank-check/done.txt", "ok") end
end)
