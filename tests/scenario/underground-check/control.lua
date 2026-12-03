-- Prova dei nastri sotterranei: 4 linee (E, O, N, S) nastro -> ingresso -> 3 caselle
-- -> uscita -> nastro, con piastre immesse all'inizio. Report e screenshot in
-- script-output/underground-check/.

local D = defines.direction
local lines = {
  {name = "est", dir = D.east, start = {0, 0}, step = {1, 0}},
  {name = "ovest", dir = D.west, start = {10, 4}, step = {-1, 0}},
  {name = "nord", dir = D.north, start = {15, 10}, step = {0, -1}},
  {name = "sud", dir = D.south, start = {19, 0}, step = {0, 1}},
}

local function build(s)
  for _, e in pairs(s.find_entities_filtered({area = {{-5, -5}, {30, 20}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -5, 30 do for y = -5, 20 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  s.set_tiles(tiles)
  storage.lines = {}
  for _, l in pairs(lines) do
    local function at(i) return {l.start[1] + l.step[1] * i + 0.5, l.start[2] + l.step[2] * i + 0.5} end
    local first, after = nil, {}
    for i = 0, 10 do
      local e
      if i == 3 then
        e = s.create_entity({name = "underground-belt", position = at(i), direction = l.dir, type = "input", force = "player", raise_built = true})
      elseif i == 7 then
        e = s.create_entity({name = "underground-belt", position = at(i), direction = l.dir, type = "output", force = "player", raise_built = true})
      elseif i < 3 or i > 7 then
        e = s.create_entity({name = "transport-belt", position = at(i), direction = l.dir, force = "player", raise_built = true})
        if i > 7 then after[#after + 1] = e end
      end
      if i == 0 then first = e end
    end
    storage.lines[#storage.lines + 1] = {name = l.name, first = first, after = after}
  end
end

script.on_event(defines.events.on_player_created, function()
  build(game.surfaces[1])
  storage.t0 = game.tick
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t < 360 and t % 8 == 0 then
    for _, l in pairs(storage.lines) do
      pcall(function() l.first.get_transport_line(1).insert_at_back({name = "iron-plate", count = 1}) end)
    end
  end
  if t == 420 then
    local out = {}
    for _, l in pairs(storage.lines) do
      local n = 0
      for _, b in pairs(l.after) do
        for line = 1, 2 do n = n + b.get_transport_line(line).get_item_count() end
      end
      out[#out + 1] = string.format("%-6s piastre sui nastri dopo l'uscita: %d", l.name, n)
    end
    helpers.write_file("underground-check/report.txt", table.concat(out, "\n") .. "\n", false)
    for _, c in pairs({{x = 5.5, y = 2.5, n = "est-ovest"}, {x = 17.5, y = 5.5, n = "nord-sud"}}) do
      game.take_screenshot({surface = game.surfaces[1], position = {x = c.x, y = c.y}, resolution = {x = 900, y = 800},
        zoom = 2.5, daytime = 0, path = "underground-check/" .. c.n .. ".png", show_entity_info = false, force_render = true})
    end
  end
  if t == 430 then helpers.write_file("underground-check/done.txt", "ok") end
end)
