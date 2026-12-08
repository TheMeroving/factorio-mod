-- Alberi: tutte le varianti, gli stadi dell'inquinamento, i ceppi, le strutture accanto, la notte, il vento (due
-- istanti) e i boschi veri di una mappa a seme fisso. Va bene anche senza il mod, per il confronto col vanilla.
local OUT = "trees-check/"
local WET = {"tree-01", "tree-04", "tree-05", "tree-02", "tree-07", "tree-03"}
local DRY = {"tree-02-red", "tree-08", "tree-09", "tree-06", "tree-08-brown", "tree-09-brown", "tree-06-brown", "tree-08-red", "tree-09-red"}
local DEAD = {"dry-tree", "dead-tree-desert", "dead-grey-trunk", "dead-dry-hairy-tree", "dry-hairy-tree"}
local function shot(name, s, pos, res, zoom, day)
  game.take_screenshot({surface = s, position = pos, resolution = res, zoom = zoom, show_entity_info = false, path = OUT .. name .. ".png", daytime = day or 0, force_render = true})
end
local report = {}
local function tree(c, name, pos, variation, stage, gray)
  local e = c.create_entity({name = name, position = pos, force = "neutral"})
  if not e then report[#report + 1] = "NON CREATO " .. name; return end
  if variation then e.graphics_variation = variation end
  if stage then e.tree_stage_index = stage end
  if gray then e.tree_gray_stage_index = gray end
  return e
end
script.on_init(function()
  local c = game.create_surface("campioni", {width = 600, height = 600, default_enable_all_autoplace_controls = false}); c.show_clouds = false
  c.request_to_generate_chunks({60, 60}, 6); c.force_generate_chunk_requests()
  for _, e in pairs(c.find_entities()) do e.destroy() end
  local t = {}
  for x = -20, 140 do for y = -20, 170 do t[#t + 1] = {name = (y < 43 or y >= 150) and "grass-1" or "sand-1", position = {x, y}} end end
  c.set_tiles(t); c.destroy_decoratives({})
  local y = 5
  for _, l in pairs({WET, DRY, DEAD}) do for _, n in pairs(l) do
    for i = 1, 8 do tree(c, n, {i * 5, y}, i) end
    if l ~= DEAD then
      local e = tree(c, n, {50, y}, 1)
      for k = 1, e.tree_stage_index_max do tree(c, n, {45 + k * 5, y}, 1, k) end
      report[#report + 1] = n .. " stadi " .. e.tree_stage_index_max .. " grigi " .. e.tree_gray_stage_index_max .. " colori " .. e.tree_color_index_max
      tree(c, n, {75, y}, 1, 1, e.tree_gray_stage_index_max)
      for k = 1, 3 do local q = tree(c, n, {75 + k * 3, y}, k); q.die() end
    end
    y = y + 7
  end end
  local i = 0                                            -- strutture fra gli alberi
  for _, n in pairs({"assembling-machine-2", "steel-chest", "storage-tank", "medium-electric-pole", "electric-mining-drill"}) do
    c.create_entity({name = n, position = {i * 9 + 5, 160}, force = "player"})
    for k = 0, 2 do tree(c, WET[(i + k) % 6 + 1], {i * 9 + 8.2, 157.5 + k * 2.2}); tree(c, WET[(i + k + 3) % 6 + 1], {i * 9 + 2.2, 158.2 + k * 2.2}) end
    i = i + 1
  end
  local m = game.surfaces[1].map_gen_settings; m.seed = 4242
  m.property_expression_names = {["control:moisture:frequency"] = "3", ["control:temperature:frequency"] = "3"}
  local s = game.create_surface("mappa", m); s.show_clouds = false
  s.request_to_generate_chunks({0, 0}, 11); s.force_generate_chunk_requests()
  m.property_expression_names["control:moisture:bias"] = "-0.35"     -- stessa mappa, ma arida
  local d = game.create_surface("arida", m); d.show_clouds = false
  d.request_to_generate_chunks({0, 0}, 11); d.force_generate_chunk_requests()
end)
script.on_event(defines.events.on_tick, function(ev)
  local c, wet, arid = game.surfaces["campioni"], game.surfaces["mappa"], game.surfaces["arida"]
  if ev.tick == 60 then
    shot("umidi", c, {44, 21}, {2880, 1500}, 1); shot("secchi", c, {44, 75}, {2880, 2150}, 1); shot("morti", c, {23, 122}, {1500, 1200}, 1)
    shot("strutture", c, {23, 159}, {1600, 450}, 1); shot("notte", c, {23, 159}, {1600, 450}, 1, 0.5); shot("vicino", c, {20, 23}, {1800, 1100}, 2); shot("vento_1", c, {20, 33}, {1000, 700}, 2)
    for _, l in pairs({WET, DRY, DEAD}) do for _, n in pairs(l) do
      local s = l == DRY and arid or wet
      local q = s.find_entities_filtered({name = n}); report[#report + 1] = n .. " sulla mappa " .. #q
      if #q > 0 then
        local best, bn = q[1], -1
        for k = 1, #q, math.max(1, math.floor(#q / 60)) do local z = s.count_entities_filtered({name = n, position = q[k].position, radius = 10}); if z > bn then best, bn = q[k], z end end
        shot("mappa_" .. n, s, best.position, {1280, 800}, 1)
      end
    end end
    shot("mappa_larga", wet, {0, 0}, {2560, 1600}, 0.12); shot("mappa_media", wet, {60, 60}, {2560, 1600}, 0.3); shot("arida_media", arid, {60, 60}, {2560, 1600}, 0.3)
  end
  if ev.tick == 150 then shot("vento_2", c, {20, 33}, {1000, 700}, 2) end
  if ev.tick == 210 then helpers.write_file(OUT .. "report.txt", table.concat(report, "\n") .. "\n"); helpers.write_file(OUT .. "done.txt", "ok") end
end)
