-- Prova degli splitter: una linea per direzione, nastro -> splitter -> due nastri.
-- Le piastre entrano solo dalla corsia sinistra: lo splitter deve dividerle sui due nastri
-- d'uscita. Report e screenshot (anche una sequenza per i rulli) in script-output/splitter-check/.

local D = defines.direction
local lines = {
  {name = "nord", dir = D.north, origin = {2, 10}, fwd = {0, -1}, side = {1, 0}},
  {name = "est", dir = D.east, origin = {8, 14}, fwd = {1, 0}, side = {0, 1}},
  {name = "sud", dir = D.south, origin = {24, 2}, fwd = {0, 1}, side = {-1, 0}},
  {name = "ovest", dir = D.west, origin = {40, 20}, fwd = {-1, 0}, side = {0, -1}},
}

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-5, -5}, {50, 30}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -5, 50 do for y = -5, 30 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  s.set_tiles(tiles)
  storage.lines = {}
  for _, l in pairs(lines) do
    local function at(i, lane)
      return {l.origin[1] + l.fwd[1] * i + l.side[1] * lane + 0.5, l.origin[2] + l.fwd[2] * i + l.side[2] * lane + 0.5}
    end
    local first = s.create_entity({name = "transport-belt", position = at(0, 0), direction = l.dir, force = "player"})
    for i = 1, 2 do s.create_entity({name = "transport-belt", position = at(i, 0), direction = l.dir, force = "player"}) end
    -- splitter: centro fra le due corsie, alla posizione 3
    local c = at(3, 0)
    local sp = s.create_entity({name = "splitter", direction = l.dir, force = "player",
      position = {c[1] + l.side[1] * 0.5, c[2] + l.side[2] * 0.5}})
    local outs = {{}, {}}
    for lane = 0, 1 do
      for i = 4, 9 do
        outs[lane + 1][#outs[lane + 1] + 1] = s.create_entity({name = "transport-belt", position = at(i, lane), direction = l.dir, force = "player"})
      end
    end
    storage.lines[#storage.lines + 1] = {name = l.name, first = first, outs = outs, splitter = sp}
  end
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

local function count(belts)
  local n = 0
  for _, b in pairs(belts) do for line = 1, 2 do n = n + b.get_transport_line(line).get_item_count() end end
  return n
end

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t < 400 and t % 6 == 0 then
    for _, l in pairs(storage.lines) do
      pcall(function() l.first.get_transport_line(1).insert_at_back({name = "iron-plate", count = 1}) end)
    end
  end
  if t == 420 then
    local out = {}
    for _, l in pairs(storage.lines) do
      out[#out + 1] = string.format("%-6s splitter=%s  piastre a sinistra: %d  a destra: %d", l.name,
        tostring(l.splitter and l.splitter.valid), count(l.outs[1]), count(l.outs[2]))
    end
    helpers.write_file("splitter-check/report.txt", table.concat(out, "\n") .. "\n", false)
  end
  if t == 421 then
    for _, l in pairs(storage.lines) do
      local p = l.splitter.position
      game.take_screenshot({surface = game.surfaces[1], position = p, resolution = {x = 600, y = 600},
        zoom = 3, daytime = 0, path = "splitter-check/" .. l.name .. ".png", show_entity_info = false, force_render = true})
    end
  end
  if t >= 422 and t < 470 and (t - 422) % 2 == 0 then
    game.take_screenshot({surface = game.surfaces[1], position = storage.lines[1].splitter.position,
      resolution = {x = 500, y = 400}, zoom = 3, daytime = 0,
      path = string.format("splitter-check/seq-%02d.png", (t - 422) / 2), show_entity_info = false, force_render = true})
  end
  if t == 480 then helpers.write_file("splitter-check/done.txt", "ok") end
end)
