-- Robot: logistici fra due casse, costruttori su una fila di fantasmi, poi robot abbattuti e relitti.
-- Giro 1 di giorno, giro 2 di notte; foto ogni 4 tick, stati e posizioni in report.txt.
local OUT = "robot-check/"
local function S() return game.surfaces[1] end
local function log_line(t) helpers.write_file(OUT .. "report.txt", t .. "\n", true) end

local function put(name, x, y, extra)
  local def = {name = name, position = {x, y}, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do def[k] = v end
  return assert(S().create_entity(def), name)
end

script.on_init(function()
  local s = S()
  s.request_to_generate_chunks({0, 0}, 4); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities({{-80, -80}, {80, 80}})) do if e.type ~= "character" then e.destroy() end end
  for _, e in pairs(s.find_entities({{70, 70}, {110, 110}})) do e.destroy() end
  local tiles = {}
  for x = 75, 105 do for y = 75, 105 do tiles[#tiles + 1] = {name = "concrete", position = {x, y}} end end
  for x = -60, 60 do for y = -60, 60 do tiles[#tiles + 1] = {name = y < -12 and "grass-1" or "concrete", position = {x, y}} end end
  s.set_tiles(tiles)
  s.always_day = true
  put("electric-energy-interface", -20, 8).electric_buffer_size = 1e10
  put("substation", -6, 6)
  local port = put("roboport", 0, 0)
  storage.port = port
  local from = put("passive-provider-chest", -9.5, -4.5)
  from.insert({name = "iron-plate", count = 4000})
  for k, p in pairs({{9.5, -5.5}, {8.5, 7.5}, {-8.5, 8.5}}) do
    local to = put("requester-chest", p[1], p[2])
    to.get_requester_point().get_section(1).set_slot(1, {value = {type = "item", name = "iron-plate", quality = "normal"}, min = 1000})
  end
  put("storage-chest", -11.5, 3.5).insert({name = "stone-wall", count = 200})
end)

local FAR = {90, 90}                                 -- fuori da ogni rete: restano sospesi dove sono
local function shot(name, pos, res, zoom, night)
  game.take_screenshot({surface = S(), position = pos, resolution = res, zoom = zoom, show_entity_info = false,
    path = OUT .. name .. ".png", daytime = night and 0.5 or 0, force_render = true})
end

local function walls(y)
  for x = 4, 13 do S().create_entity({name = "entity-ghost", inner_name = "stone-wall", position = {x + 0.5, y}, force = "player"}) end
end

script.on_event(defines.events.on_tick, function(ev)
  local t = ev.tick
  if t <= 360 and t % 15 == 0 then storage.port.insert({name = "logistic-robot", count = 1}); storage.port.insert({name = "construction-robot", count = 1}) end   -- uno alla volta, non impilati
  if t == 30 then walls(1.5) end
  if t == 700 then walls(3.5) end
  if t >= 400 and t < 640 and t % 4 == 0 then shot(string.format("g_%03d", t), {0, 0}, {1536, 1152}, 1) end
  if t >= 420 and t < 780 and t % 3 == 0 then shot(string.format("muro_%03d", t), {9, 1}, {768, 448}, 2) end
  if t >= 800 and t < 920 and t % 8 == 0 then shot(string.format("n_%03d", t), {3, 0}, {1536, 1152}, 1, true) end
  if t >= 1140 and t < 1400 and t % 4 == 0 then shot(string.format("nmuro_%04d", t), {9, 2}, {768, 448}, 2, true) end
  if t == 930 then                                     -- fermi, uno per tipo, poi abbattuti
    storage.still = {}
    for k = 0, 5 do storage.still[k] = put(k % 2 == 0 and "logistic-robot" or "construction-robot", FAR[1] - 7.5 + k * 3, FAR[2] + 1)
      pcall(function() storage.still[k].orientation = k / 6 end)
    end
  end
  if t >= 940 and t < 972 then shot(string.format("fermi_%03d", t), FAR, {1280, 384}, 2) end
  if t == 975 then for _, e in pairs(storage.still) do if e.valid then e.die() end end end
  if t > 975 and t < 1100 and t % 5 == 0 then shot(string.format("cade_%04d", t), FAR, {1280, 384}, 2) end
  if t == 1300 then shot("relitti", FAR, {1280, 512}, 2) end
  if t % 100 == 0 then
    local c = {}
    for _, e in pairs(S().find_entities_filtered({type = {"logistic-robot", "construction-robot"}})) do c[e.name] = (c[e.name] or 0) + 1 end
    log_line(string.format("tick %d logistici %d costruttori %d muri %d relitti %d", t, c["logistic-robot"] or 0, c["construction-robot"] or 0,
      S().count_entities_filtered({name = "stone-wall"}), S().count_entities_filtered({type = "corpse"})))
  end
  if t == 1440 then                                    -- riparazione: la posa col saldatore
    storage.port.insert({name = "repair-pack", count = 50})
    for k = 0, 2 do local e = put("steel-furnace", 8 + k * 3, -3); e.health = 20 end
  end
  if t >= 1500 and t < 1740 then
    if t % 2 == 0 then shot(string.format("rip_%04d", t), {10, -3}, {768, 384}, 2) end
    if t % 40 == 1 then shot(string.format("nrip_%04d", t), {10, -3}, {768, 384}, 2, true) end
  end
  if t == 1780 then helpers.write_file(OUT .. "done.txt", "ok") end
end)
