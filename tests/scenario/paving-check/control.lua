-- Pavimentazioni: per pietra, cemento e cemento raffinato un piazzale con rientranza, buchi, isole,
-- strisce nei due versi e strutture sopra; i tre materiali a contatto; pavimento sulla riva.
local OUT = "paving-check/"
local MAT = {{"stone-path"}, {"concrete", "hazard-concrete-left", "hazard-concrete-right"}, {"refined-concrete", "refined-hazard-concrete-left", "refined-hazard-concrete-right"}}
local STEP = 32
local s

local function shot(name, pos, res, zoom, day)
  game.take_screenshot({surface = s, position = pos, resolution = res, zoom = zoom, show_entity_info = false, path = OUT .. name .. ".png", daytime = day or 0, force_render = true})
end
local function fill(t, name, x1, y1, x2, y2)
  for x = x1, x2 - 1 do for y = y1, y2 - 1 do t[#t + 1] = {name = name, position = {x, y}} end end
end
local function put(name, x, y, extra)
  local e = {name = name, position = {x, y}, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do e[k] = v end
  return s.create_entity(e)
end

script.on_init(function()
  s = game.create_surface("piazzali", {width = 300, height = 200, default_enable_all_autoplace_controls = false})
  s.always_day = true; s.show_clouds = false
  s.request_to_generate_chunks({48, 16}, 6); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities()) do e.destroy() end
  local t = {}
  fill(t, "grass-2", -30, -30, 130, 70)
  fill(t, "dirt-4", -30, 14, 130, 70)
  s.set_tiles(t); s.destroy_decoratives({})
  t = {}
  for i, m in pairs(MAT) do
    local x = (i - 1) * STEP
    fill(t, m[1], x + 2, 2, x + 28, 20)
    if m[2] then
      fill(t, m[2], x + 2, 2, x + 28, 4); fill(t, m[3], x + 20, 8, x + 26, 14)
    end
    fill(t, "grass-2", x + 24, 2, x + 28, 6)                -- rientranza
    fill(t, "grass-2", x + 4, 16, x + 5, 17); fill(t, "dirt-4", x + 7, 16, x + 9, 18); fill(t, "dirt-4", x + 11, 16, x + 14, 17)
    fill(t, m[1], x + 29, 8, x + 30, 9); fill(t, m[1], x + 29, 11, x + 31, 13); fill(t, m[1], x + 28, 15, x + 32, 16)
    for k = 1, 3 do fill(t, MAT[k][1], x + 2 + (k - 1) * 6, 24, x + 8 + (k - 1) * 6, 30) end
  end
  fill(t, "water", 0, 34, 96, 46)
  for i, m in pairs(MAT) do fill(t, m[1], (i - 1) * STEP + 6, 32, (i - 1) * STEP + 16, 38) end
  for i, m in pairs(MAT) do                                  -- riva irregolare: scalini, pontile, isola, pozza
    local x = (i - 1) * STEP
    fill(t, m[1], x + 19, 33, x + 21, 40); fill(t, m[1], x + 21, 33, x + 23, 37); fill(t, m[1], x + 23, 33, x + 26, 35)
    fill(t, m[1], x + 2, 40, x + 5, 42); fill(t, "water", x + 10, 33, x + 11, 34); fill(t, "water", x + 12, 34, x + 14, 36)
  end
  fill(t, "out-of-map", 0, 60, 60, 68)                        -- bordo della mappa
  for i, m in pairs(MAT) do fill(t, m[1], (i - 1) * 14 + 4, 57, (i - 1) * 14 + 12, 63) end
  for k, c in pairs({"red", "green", "blue", "orange", "yellow", "pink", "purple", "black", "brown", "cyan", "acid"}) do
    fill(t, c .. "-refined-concrete", (k - 1) * 4, 50, (k - 1) * 4 + 3, 54)
  end
  s.set_tiles(t); s.destroy_decoratives({})
  for k, n in pairs({"concrete", "hazard-concrete", "refined-concrete", "refined-hazard-concrete"}) do
    s.create_entity({name = "item-on-ground", position = {48 + k * 1.5, 52}, stack = {name = n, count = 1}})
  end
  for i = 1, 3 do
    local x = (i - 1) * STEP
    put("assembling-machine-2", x + 5.5, 7.5); put("assembling-machine-3", x + 9.5, 7.5); put("electric-furnace", x + 13.5, 7.5)
    put("storage-tank", x + 23.5, 11.5); put("steel-chest", x + 16.5, 6.5); put("medium-electric-pole", x + 16.5, 8.5); put("chemical-plant", x + 18.5, 11.5 + 5)
    for k = 3, 18 do put("transport-belt", x + k + 0.5, 11.5, {direction = defines.direction.east}) end
    for _, k in pairs({5.5, 9.5, 13.5}) do put("inserter", x + k, 10.5, {direction = defines.direction.north}) end
    for k = 5, 12 do put("pipe", x + k + 0.5, 13.5) end
  end
end)

script.on_event(defines.events.on_tick, function(ev)
  if ev.tick == 60 then
    for i = 1, 3 do
      local x = (i - 1) * STEP
      shot("piazzale_" .. i, {x + 16, 11}, {1024, 704}, 1); shot("notte_" .. i, {x + 16, 11}, {1024, 704}, 1, 0.5)
      shot("contatti_" .. i, {x + 14, 34}, {1792, 1280}, 2); shot("vicino_" .. i, {x + 21, 7}, {1024, 704}, 2)
    end
    shot("colorati", {28, 52}, {1920, 256}, 1)
    shot("bordo_mappa", {24, 61}, {1536, 384}, 1)
    shot("insieme", {48, 20}, {1600, 900}, 0.5)
  end
  if ev.tick == 120 then helpers.write_file(OUT .. "report.txt", "ok\n"); helpers.write_file(OUT .. "done.txt", "ok") end
end)
