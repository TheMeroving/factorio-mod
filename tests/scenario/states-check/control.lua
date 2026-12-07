-- Stati che metal-check non mostra: accumulatori in carica e in scarica, iride del roboport, coperchi
-- delle casse logistiche, segnali rossi, gialli e blu con un treno in marcia.
-- Scatti in sequenza in script-output/states-check/ e report.txt con gli stati letti dal gioco.
local D = defines.direction
local FRONT = defines.rail_direction.front
local function S() return game.surfaces[1] end

local function put(name, x, y, dir)
  local e = S().create_entity({name = name, position = {x, y}, direction = dir, force = "player", create_build_effect_smoke = false})
  if not e then error("non creato: " .. name) end
  return e
end

local function extend(rend, turn)
  for _, x in pairs(rend.get_rail_extensions("rail")) do
    if (x.goal.direction - rend.location.direction + 24) % 16 - 8 == turn then
      local r = S().find_entity(x.name, x.position)
      r = put(x.name, x.position.x or x.position[1], x.position.y or x.position[2], x.direction)
      for _, k in pairs({defines.rail_direction.front, defines.rail_direction.back}) do
        local q = r.get_rail_end(k)
        if q.location.position.x == x.goal.position.x and q.location.position.y == x.goal.position.y then return r, q end
      end
    end
  end
  error("nessun prolungamento " .. turn)
end

local function route(x, y, d, turns)
  local r = put("straight-rail", x, y, d)
  local q, list = r.get_rail_end(defines.rail_direction.front), {r}
  for _, t in pairs(turns) do r, q = extend(q, t); list[#list + 1] = r end
  return list
end

local function signal(name, rail_end)
  local l = rail_end.out_signal_location
  local e = put(name, l.position.x, l.position.y, l.direction)
  storage.signals[#storage.signals + 1] = e
end

local function build()
  local s = S()
  storage.signals = {}
  s.always_day, s.peaceful_mode = true, true
  local tiles = {}
  for x = -10, 90 do for y = -10, 60 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  for _, e in pairs(s.find_entities_filtered({area = {{-10, -10}, {90, 60}}})) do if e.type ~= "character" then e.destroy() end end
  s.destroy_decoratives({area = {{-10, -10}, {90, 60}}})
  -- in carica (dai pannelli) e in scarica (sul radar)
  put("solar-panel", 61.5, 1.5); put("substation", 64, 2); storage.charge = put("accumulator", 66, 2)
  put("radar", 33.5, 1.5); put("substation", 36, 2); storage.discharge = put("accumulator", 38, 2); storage.discharge.energy = 5e6
  -- rete logistica: ogni cassa ha qualcosa da dare o da ricevere
  put("electric-energy-interface", 1, 15).electric_buffer_size = 1e10; put("substation", 3, 15)
  local r = put("roboport", 7, 15); r.insert({name = "logistic-robot", count = 8}); storage.port = r
  put("passive-provider-chest", 12.5, 12.5).insert({name = "iron-plate", count = 2000})
  put("active-provider-chest", 14.5, 12.5).insert({name = "copper-plate", count = 2000})
  put("storage-chest", 16.5, 12.5)
  for k, n in pairs({"buffer-chest", "requester-chest"}) do
    put(n, 16.5 + 2 * k, 12.5).get_requester_point().add_section().set_slot(1, {value = {type = "item", name = "iron-plate", quality = "normal"}, min = 900})
  end
  -- linea verso est con una diramazione occupata
  local base = route(1, 31, D.east, {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0})
  signal("rail-signal", base[9].get_rail_end(FRONT))
  signal("rail-chain-signal", base[15].get_rail_end(FRONT))
  signal("rail-signal", base[24].get_rail_end(FRONT))
  local q, r2 = base[17].get_rail_end(FRONT)
  for _, t in pairs({1, 1, 0}) do r2, q = extend(q, t) end
  signal("rail-signal", q)
  for k = 1, 6 do r2, q = extend(q, 0); if k == 4 then storage.park = r2 end end
  local l = storage.park.get_rail_end(FRONT).location
  put("locomotive", storage.park.position.x, storage.park.position.y, l.direction)
  put("train-stop", 69, 33, D.east).backer_name = "Est"
  local lo = put("locomotive", 6, 31, D.east); lo.insert({name = "coal", count = 50})
  storage.lo = lo
end

local function go()
  local t = storage.lo.train
  t.schedule = {current = 1, records = {{station = "Est", wait_conditions = {{type = "inactivity", compare_type = "and", ticks = 60000}}}}}
  t.manual_mode = false
end

local function shot(name, x, y, w, h, zoom, daytime)
  game.take_screenshot({surface = S(), position = {x, y}, resolution = {w * 32 * zoom, h * 32 * zoom}, zoom = zoom, daytime = daytime or 0,
    path = "states-check/" .. name .. ".png", show_entity_info = false, force_render = true})
end

script.on_event(defines.events.on_player_created, function() build(); storage.t0 = game.tick end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  local names = {}
  for k, v in pairs(defines.signal_state) do names[v] = k end
  local chain = {}
  for k, v in pairs(defines.chain_signal_state) do chain[v] = k end
  if t == 60 then shot("accu-carica", 66, 2, 4, 4, 2); shot("accu-scarica", 38, 2, 4, 4, 2); shot("accu-carica-notte", 66, 2, 4, 4, 2, 0.5) end
  if t == 60 then shot("segnali-fermo", 38, 34, 50, 16, 1); go() end
  if t >= 20 and t <= 1200 and t % 10 == 0 then shot(string.format("rete-%04d", t), 13, 14, 18, 8, 1.5) end
  if t > 60 and t <= 700 and t % 30 == 0 then
    shot(string.format("linea-%04d", t), 36, 33, 72, 16, 1)
    local st = {}
    for _, g in pairs(storage.signals) do st[#st + 1] = g.type == "rail-chain-signal" and "catena:" .. chain[g.chain_signal_state] or names[g.signal_state] end
    helpers.write_file("states-check/report.txt", string.format("%d x=%.1f %s carica %.0f scarica %.0f\n", t, storage.lo.position.x, table.concat(st, " "), storage.charge.energy, storage.discharge.energy), true)
  end
  if t == 300 then shot("linea-notte", 36, 33, 72, 16, 1, 0.5) end
  if t == 170 then shot("marcia-notte", storage.lo.position.x + 3, 31, 22, 10, 2, 0.5) end
  if t % 100 == 0 and t <= 1200 then
    local c = {}
    for _, g in pairs(S().find_entities_filtered({type = "logistic-container"})) do c[#c + 1] = g.name .. "=" .. g.get_inventory(defines.inventory.chest).get_item_count() end
    helpers.write_file("states-check/report.txt", t .. " " .. table.concat(c, " ") .. "\n", true)
  end
  if t == 1210 then helpers.write_file("states-check/done.txt", "ok") end
end)
