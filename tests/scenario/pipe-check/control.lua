-- Prova dei tubi: tutte le varianti di giunzione (dritti con e senza finestra, isolato,
-- 4 curve, 4 T, croce, 4 terminali), tubi sotterranei nelle 4 direzioni, coperture dei
-- collegamenti liberi su serbatoio, caldaia e pompa. Acqua da una pompa nella rete
-- principale per vedere il fluido nelle finestre. Report e screenshot in
-- script-output/pipe-check/.

local D = defines.direction

-- '#' = tubo; ogni riga e una y, ogni carattere una x (dall'origine data)
local MAPS = {
  {x0 = 0, y0 = 1, rows = {
    "...#.........",
    "...#.........",
    ".#######.....",
    ".#.#...#.....",
    ".###...####..",
    "...#...#..#..",
    "...#...#..#..",
    ".......#.....",
  }},
  -- croce con 4 terminali
  {x0 = 0, y0 = 11, rows = {"..#..", ".###.", "..#.."}},
  -- anello con curve e T in alto e in basso
  {x0 = 6, y0 = 11, rows = {"#####", "#.#.#", "#####"}},
  -- tubo isolato
  {x0 = 12, y0 = 11, rows = {"#"}},
  -- dritti lunghi (finestre)
  {x0 = 0, y0 = 16, rows = {"##########"}},
}

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-10, -10}, {40, 30}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -10, 40 do for y = -10, 30 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  for x = 0, 7 do for y = -4, -1 do tiles[#tiles + 1] = {name = "water", position = {x, y}} end end
  s.set_tiles(tiles)
  storage.pump = s.create_entity({name = "offshore-pump", position = {3.5, 0.5}, direction = D.north, force = "player"})
  storage.pumps2 = s.create_entity({name = "offshore-pump", position = {6.5, 0.5}, direction = D.north, force = "player"})
  for _, m in pairs(MAPS) do
    for j, row in pairs(m.rows) do
      for i = 1, #row do
        if row:sub(i, i) == "#" then
          s.create_entity({name = "pipe", position = {m.x0 + i - 1 + 0.5, m.y0 + j - 1 + 0.5}, force = "player"})
        end
      end
    end
  end
  -- tubi sotterranei: coppia verticale e coppia orizzontale, con un tubo in superficie
  local function ptg(pos, dir) s.create_entity({name = "pipe-to-ground", position = pos, direction = dir, force = "player"}) end
  ptg({15.5, 1.5}, D.north); ptg({15.5, 5.5}, D.south)
  s.create_entity({name = "pipe", position = {15.5, 0.5}, force = "player"})
  s.create_entity({name = "pipe", position = {15.5, 6.5}, force = "player"})
  ptg({14.5, 9.5}, D.west); ptg({19.5, 9.5}, D.east)
  s.create_entity({name = "pipe", position = {13.5, 9.5}, force = "player"})
  s.create_entity({name = "pipe", position = {20.5, 9.5}, force = "player"})
  -- coperture: serbatoio e caldaia senza tubi
  s.create_entity({name = "storage-tank", position = {19.5, 3.5}, direction = D.north, force = "player"})
  s.create_entity({name = "boiler", position = {24.5, 4}, direction = D.north, force = "player"})
  s.create_entity({name = "storage-tank", position = {24.5, 13.5}, direction = D.east, force = "player"})
  -- caldaie nelle 4 direzioni con un tubo su ogni collegamento (acqua ai lati, vapore)
  local function boiler(pos, dir, list)
    s.create_entity({name = "boiler", position = pos, direction = dir, force = "player"})
    for _, p in pairs(list) do s.create_entity({name = "pipe", position = p, force = "player"}) end
  end
  boiler({32.5, 2}, D.north, {{30.5, 2.5}, {29.5, 2.5}, {34.5, 2.5}, {35.5, 2.5}, {32.5, 0.5}, {32.5, -0.5}})
  boiler({32, 8.5}, D.east, {{31.5, 6.5}, {31.5, 5.5}, {31.5, 10.5}, {31.5, 11.5}, {33.5, 8.5}, {34.5, 8.5}})
  boiler({32.5, 15}, D.south, {{30.5, 14.5}, {29.5, 14.5}, {34.5, 14.5}, {35.5, 14.5}, {32.5, 16.5}, {32.5, 17.5}})
  boiler({33, 21.5}, D.west, {{33.5, 19.5}, {33.5, 18.5}, {33.5, 23.5}, {33.5, 24.5}, {31.5, 21.5}, {30.5, 21.5}})
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

local function shot(path, pos, res, zoom)
  game.take_screenshot({surface = game.surfaces[1], position = pos, resolution = res, zoom = zoom,
    daytime = 0, path = "pipe-check/" .. path, show_entity_info = false, force_render = true})
end

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t == 300 then
    local out, n, wet = {}, 0, 0
    for _, p in pairs(game.surfaces[1].find_entities_filtered({name = {"pipe", "pipe-to-ground"}})) do
      n = n + 1
      local a = 0
      for _, v in pairs(p.get_fluid_contents()) do a = a + v end
      if a > 0 then wet = wet + 1 end
    end
    out[#out + 1] = string.format("tubi: %d, con acqua: %d", n, wet)
    out[#out + 1] = "pompa: stato=" .. tostring(storage.pump.status)
    helpers.write_file("pipe-check/report.txt", table.concat(out, "\n") .. "\n", false)
    shot("tutto.png", {12.5, 6}, {x = 1800, y = 1300}, 2)
    shot("rete.png", {6, 4.5}, {x = 960, y = 760}, 4)
    shot("varianti.png", {6.5, 13}, {x = 960, y = 420}, 4)
    shot("finestre.png", {5, 16.5}, {x = 760, y = 200}, 4)
    shot("sotterranei.png", {17, 5}, {x = 600, y = 760}, 4)
    shot("coperture.png", {22, 4}, {x = 860, y = 520}, 3)
    shot("caldaie-1.png", {32.5, 4.5}, {x = 600, y = 900}, 2.5)
    shot("caldaie-2.png", {32.5, 18.5}, {x = 600, y = 900}, 2.5)
    shot("coperture-2.png", {24.5, 13.5}, {x = 420, y = 420}, 3)
  end
  if t == 320 then helpers.write_file("pipe-check/done.txt", "ok") end
end)
