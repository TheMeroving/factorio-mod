-- Terreno: mappa naturale (vista larga e da vicino), campionario dei terreni e delle pavimentazioni con alcune strutture.
local OUT = "terrain-check/"
local NAT = {"grass-1", "grass-2", "grass-3", "grass-4", "dry-dirt", "dirt-1", "dirt-2", "dirt-3", "dirt-4", "dirt-5", "dirt-6", "dirt-7",
  "sand-1", "sand-2", "sand-3", "red-desert-0", "red-desert-1", "red-desert-2", "red-desert-3", "landfill"}
local ART = {"stone-path", "concrete", "refined-concrete", "hazard-concrete-left", "refined-hazard-concrete-left"}
local SIDE = 12
local function S() return game.surfaces["mappa"] end   -- seme fisso: stessa mappa a ogni lancio
local PUNTI = {{0, 0}, {120, 0}, {-120, 0}, {0, 120}, {0, -120}, {200, 200}, {-200, 200}, {200, -200}, {-200, -200}}

local function shot(name, pos, res, zoom, s)
  game.take_screenshot({surface = s or S(), position = pos, resolution = res, zoom = zoom, show_entity_info = false, path = OUT .. name .. ".png", daytime = 0, force_render = true})
end

local function props(s, x, y)                         -- le stesse strutture su ogni campione
  for _, p in pairs({{"assembling-machine-2", 3.5, 4.5}, {"steel-chest", 6.5, 3.5}, {"storage-tank", 8.5, 8.5}, {"medium-electric-pole", 6.5, 5.5}}) do
    s.create_entity({name = p[1], position = {x + p[2], y + p[3]}, force = "player", create_build_effect_smoke = false})
  end
  for k = 1, 5 do s.create_entity({name = "transport-belt", position = {x + k + 0.5, y + 9.5}, direction = defines.direction.east, force = "player"}) end
end

script.on_init(function()
  -- umidita' e tipo di terreno variano in fretta: erba, terra, sabbia e deserto nella stessa veduta
  local m = game.surfaces[1].map_gen_settings
  m.seed = 4242
  m.property_expression_names = {["control:moisture:frequency"] = "4", ["control:aux:frequency"] = "4"}
  local s = game.create_surface("mappa", m)
  s.always_day = true; s.show_clouds = false
  s.request_to_generate_chunks({0, 0}, 12); s.force_generate_chunk_requests()
  local c = game.create_surface("campioni", {width = 400, height = 400, default_enable_all_autoplace_controls = false})
  c.always_day = true; c.show_clouds = false
  c.request_to_generate_chunks({0, 0}, 5); c.force_generate_chunk_requests()
  for _, e in pairs(c.find_entities()) do e.destroy() end
  c.destroy_decoratives({})
  local tiles = {}
  local function block(name, i, j)
    for x = 0, SIDE - 1 do for y = 0, SIDE - 1 do tiles[#tiles + 1] = {name = name, position = {i * SIDE + x, j * SIDE + y}} end end
  end
  for k, n in pairs(NAT) do block(n, (k - 1) % 5, math.floor((k - 1) / 5)) end
  for k, n in pairs(ART) do block(n, k - 1, 4) end
  c.set_tiles(tiles)
  c.destroy_decoratives({})
  for i = 0, 4 do for j = 0, 4 do props(c, i * SIDE, j * SIDE) end end
  for _, p in pairs(PUNTI) do
    for _, e in pairs(s.find_entities_filtered({area = {{p[1] - 7, p[2] - 7}, {p[1] + 7, p[2] + 7}}, type = {"tree", "simple-entity"}})) do e.destroy() end
    props(s, p[1] - 6, p[2] - 6)
  end
end)

local ORES = {"iron-ore", "copper-ore", "coal", "stone", "uranium-ore"}
local function ores()                                 -- minerali su sei terreni, piu' scarsi verso destra
  local c = game.surfaces["campioni"]
  local tiles = {}
  for j, n in pairs({"grass-1", "grass-4", "dirt-2", "dirt-6", "sand-2", "red-desert-1"}) do
    for x = 0, 49 do for y = 0, 7 do tiles[#tiles + 1] = {name = n, position = {x, 70 + (j - 1) * 8 + y}} end end
  end
  c.set_tiles(tiles); c.destroy_decoratives({})
  for j = 0, 5 do for i, o in pairs(ORES) do for x = 1, 8 do for y = 1, 6 do
    c.create_entity({name = o, position = {(i - 1) * 10 + x + 0.5, 70 + j * 8 + y + 0.5}, amount = math.floor(6000 / 3 ^ (x - 1)) + 1})
  end end end end
end

script.on_event(defines.events.on_tick, function(ev)
  local t = ev.tick
  if t == 10 then
    ores()
    local l = {}                                       -- discarica dentro il lago, pavimento sulla riva
    for x = 46, 54 do for y = 44, 49 do l[#l + 1] = {name = "landfill", position = {x, y}} end end
    for x = 30, 36 do for y = 40, 44 do l[#l + 1] = {name = "refined-concrete", position = {x, y}} end end
    S().set_tiles(l)
  end
  if t == 60 then
    local c = game.surfaces["campioni"]
    shot("minerali", {25, 94}, {1600, 1536}, 1, c); shot("minerali_lontano", {25, 94}, {800, 768}, 0.5, c)
    for j = 0, 4 do shot("campioni_" .. j, {SIDE * 2.5, (j + 0.5) * SIDE}, {SIDE * 5 * 32, SIDE * 32}, 1, c) end
    shot("riva", {44, 42}, {1600, 1000}, 1); shot("ferro", {-42, 40}, {1280, 800}, 0.5)
    shot("largo", {0, 0}, {1920, 1200}, 0.15)
    for k, p in pairs(PUNTI) do
      shot("natura_" .. k, p, {1280, 800}, 1); shot("medio_" .. k, p, {1280, 800}, 0.5)
    end
  end
  if t == 120 then helpers.write_file(OUT .. "report.txt", "ok\n"); helpers.write_file(OUT .. "done.txt", "ok") end
end)
