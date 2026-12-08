-- Giacimenti: chiazze ricche e tutti gli stadi su quattro terreni, strutture sopra, notte, pozzi di greggio e
-- giacimenti veri di una mappa a seme fisso. Va bene anche senza il mod, per il confronto col vanilla.
local OUT = "ores-check/"
local ORES = {"iron-ore", "copper-ore", "coal", "stone", "uranium-ore"}
local function shot(name, s, pos, res, zoom, day)
  game.take_screenshot({surface = s, position = pos, resolution = res, zoom = zoom, show_entity_info = false, path = OUT .. name .. ".png", daytime = day or 0, force_render = true})
end
local report = {}
script.on_init(function()
  local c = game.create_surface("campioni", {width = 500, height = 500, default_enable_all_autoplace_controls = false}); c.show_clouds = false
  c.request_to_generate_chunks({40, 30}, 4); c.force_generate_chunk_requests()
  for _, e in pairs(c.find_entities()) do e.destroy() end
  local t = {}
  for x = -10, 90 do for y = -10, 80 do t[#t + 1] = {name = ({"grass-1", "dirt-4", "sand-2", "red-desert-1"})[math.min(4, math.max(1, math.floor(y / 14) + 1))], position = {x, y}} end end
  c.set_tiles(t); c.destroy_decoratives({})
  for k, o in pairs(ORES) do
    local counts = prototypes.entity[o].infinite_resource and {} or {15000, 9500, 5500, 2900, 1300, 400, 150, 80}
    if o == "uranium-ore" then counts = {10000, 6330, 3670, 1930, 870, 270, 100, 50} end
    for j = 0, 3 do for x = 0, 13 do for y = 0, 10 do      -- sei colonne ricche, poi uno stadio per colonna
      c.create_entity({name = o, position = {(k - 1) * 16 + x + 0.5, j * 14 + y + 1.5}, amount = counts[x < 6 and 1 or x - 5] + 1})
    end end end
    local x0 = (k - 1) * 16
    c.create_entity({name = "electric-mining-drill", position = {x0 + 3.5, 18.5}, force = "player", direction = defines.direction.south})
    c.create_entity({name = "medium-electric-pole", position = {x0 + 6.5, 18.5}, force = "player"})
    for x = 0, 13 do c.create_entity({name = "transport-belt", position = {x0 + x + 0.5, 20.5}, direction = defines.direction.east, force = "player"}) end
  end
  for i = 0, 7 do c.create_entity({name = "crude-oil", position = {i * 9 + 4.5, 62.5}, amount = 300000}) end
  c.create_entity({name = "pumpjack", position = {7 * 9 + 4.5, 62.5}, force = "player"})
  local m = game.surfaces[1].map_gen_settings; m.seed = 4242
  local s = game.create_surface("mappa", m); s.show_clouds = false
  s.request_to_generate_chunks({0, 0}, 9); s.force_generate_chunk_requests()
end)
script.on_event(defines.events.on_tick, function(ev)
  local c, s = game.surfaces["campioni"], game.surfaces["mappa"]
  if ev.tick == 60 then
    shot("tutti", c, {39, 28}, {2560, 1840}, 1); shot("vicino", c, {23, 19}, {2000, 800}, 2); shot("lontano", c, {39, 28}, {1280, 920}, 0.5)
    shot("notte", c, {39, 19}, {2560, 420}, 1, 0.5); shot("greggio", c, {36, 62.5}, {2300, 300}, 1); shot("greggio_vicino", c, {18, 62.5}, {1600, 400}, 2)
    for _, o in pairs(ORES) do
      local l = s.find_entities_filtered({name = o}); report[#report + 1] = o .. " sulla mappa " .. #l
      if #l > 0 then
        local best = l[1]; for _, e in pairs(l) do if e.amount > best.amount then best = e end end
        shot("mappa_" .. o, s, best.position, {1280, 800}, 1); shot("mappa_" .. o .. "_lontano", s, best.position, {1280, 800}, 0.4)
      end
    end
  end
  if ev.tick == 120 then helpers.write_file(OUT .. "report.txt", table.concat(report, "\n") .. "\n"); helpers.write_file(OUT .. "done.txt", "ok") end
end)
