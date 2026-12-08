-- Rocce: tutte le varianti in fila (con e senza i riquadri di collisione), accanto alle strutture, di notte e su
-- una mappa naturale a seme fisso. Va bene anche senza il mod, per il confronto col vanilla.
local OUT = "rocks-check/"
local BIG = {{"huge-rock", 16}, {"big-rock", 20}, {"big-sand-rock", 16}}
local SMALL = {"medium-rock", "small-rock", "tiny-rock", "medium-sand-rock", "small-sand-rock"}

local function shot(name, s, pos, res, zoom, day)
  game.take_screenshot({surface = s, position = pos, resolution = res, zoom = zoom, show_entity_info = false, path = OUT .. name .. ".png", daytime = day or 0, force_render = true})
end

local report = {}
script.on_init(function()
  local c = game.create_surface("campioni", {width = 400, height = 400, default_enable_all_autoplace_controls = false})
  c.show_clouds = false
  c.request_to_generate_chunks({0, 0}, 5); c.force_generate_chunk_requests()
  for _, e in pairs(c.find_entities()) do e.destroy() end
  local t = {}
  for x = -10, 70 do for y = -10, 70 do t[#t + 1] = {name = x < 30 and "dirt-4" or "grass-1", position = {x, y}} end end
  c.set_tiles(t); c.destroy_decoratives({})
  local y = 0
  for _, b in pairs(BIG) do
    for i = 1, b[2] do
      local p = {((i - 1) % 10) * 6, y + math.floor((i - 1) / 10) * 5}
      local e = c.create_entity({name = b[1], position = p, force = "neutral"})
      e.graphics_variation = i
      report[#report + 1] = b[1] .. " " .. i .. " variante " .. e.graphics_variation
    end
    y = y + 10
  end
  for k, n in pairs(SMALL) do
    local d = {}
    for i = 0, 29 do d[#d + 1] = {name = n, position = {i * 2, 30 + k * 2}, amount = 1} end
    c.create_decoratives({decoratives = d})
  end
  for k, n in pairs({"assembling-machine-2", "steel-chest", "storage-tank", "electric-mining-drill", "medium-electric-pole"}) do
    c.create_entity({name = n, position = {k * 8 - 4, 46}, force = "player"})
    c.create_entity({name = BIG[(k - 1) % 3 + 1][1], position = {k * 8 - 0.5, 46}, force = "neutral"})
  end
  local m = game.surfaces[1].map_gen_settings
  m.seed = 4242; m.property_expression_names = {["control:moisture:frequency"] = "4", ["control:aux:frequency"] = "4"}
  m.autoplace_controls = m.autoplace_controls or {}
  m.autoplace_controls.rocks = {frequency = 3, size = 3, richness = 1}
  local s = game.create_surface("mappa", m); s.show_clouds = false
  s.request_to_generate_chunks({0, 0}, 8); s.force_generate_chunk_requests()
end)

script.on_event(defines.events.on_tick, function(ev)
  local c, s = game.surfaces["campioni"], game.surfaces["mappa"]
  if ev.tick == 60 then
    for _, e in pairs(c.find_entities_filtered({type = "simple-entity", area = {{-5, 10}, {60, 18}}})) do
      local b = e.bounding_box
      rendering.draw_rectangle({surface = c, left_top = b.left_top, right_bottom = b.right_bottom, color = {0, 1, 0}, width = 1})
    end
    shot("grandi", c, {27, 13}, {2000, 1150}, 1); shot("sassi", c, {20, 36}, {1500, 450}, 1)
    shot("strutture", c, {20, 46}, {1500, 400}, 1); shot("notte", c, {20, 46}, {1500, 400}, 1, 0.5)
    local rocks = s.find_entities_filtered({type = "simple-entity", area = {{-200, -200}, {200, 200}}})
    report[#report + 1] = "rocce sulla mappa " .. #rocks
    for k = 1, 4 do
      local r = rocks[math.floor(#rocks * k / 5)]
      if r then shot("mappa_" .. k, s, r.position, {1280, 800}, k % 2 == 0 and 0.5 or 1) end
    end
  end
  if ev.tick == 120 then
    helpers.write_file(OUT .. "report.txt", table.concat(report, "\n") .. "\n"); helpers.write_file(OUT .. "done.txt", "ok")
  end
end)
