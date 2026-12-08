-- Vetrina: tutte le strutture con la grafica del mod, sempre al lavoro. Casse e tubi infiniti danno e
-- tolgono i materiali; ogni due secondi keep() rimette carburante, ricerca, cantiere e lancia il razzo.
-- La usano lo scenario showcase (per giocarci) e showcase-check (stessa mappa, con scatti e rapporto).
local D = defines.direction
local W = defines.wire_connector_id
local FRONT, BACK = defines.rail_direction.front, defines.rail_direction.back
local V = {errors = {}}

-- Zone: nome, centro (per i pulsanti) e piazzale in cemento.
V.zones = {
  {"Forni e assemblatrici", 37, 7, {0, 1, 78, 12}}, {"Chimica e raffinerie", 37, 20, {0, 13, 78, 27}},
  {"Laboratori, pozzi, serbatoi", 37, 34, {0, 28, 78, 40}}, {"Nastri e bracci", 37, 48, {0, 41, 78, 53}},
  {"Circuiti e robot", 37, 60, {0, 54, 78, 67}}, {"Trivelle, casse, pali", 37, 73, {0, 68, 78, 79}},
  {"Silo", 102, 12, {86, 1, 122, 25}}, {"Centrale nucleare", 104, 42, {86, 29, 128, 53}},
  {"Solare e accumulatori", 104, 61, {86, 55, 122, 69}}, {"Stazione a tre vie", 64, 103}, {"Stazione nord", 84, -10},
  {"Pavimenti e terreni", -31, 28}, {"Connettori dei circuiti", -31, 82},
}

local function S() return game.surfaces[1] end
local function try(label, fn)
  local ok, err = pcall(fn)
  if not ok then V.errors[#V.errors + 1] = label .. ": " .. tostring(err) end
end

local function put(name, x, y, dir, extra)
  local def = {name = name, position = {x, y}, direction = dir, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do def[k] = v end
  local e = S().create_entity(def)
  if not e then error("non creato: " .. name .. " in " .. x .. ", " .. y, 2) end
  return e
end

local function source(x, y, items)
  local c = put("infinity-chest", x, y)
  for i, n in pairs(items) do c.set_infinity_container_filter(i, {name = n, count = 2 * prototypes.item[n].stack_size, mode = "at-least"}) end
  return c
end
local function sink(x, y)
  local c = put("infinity-chest", x, y)
  c.remove_unfiltered_items = true
  return c
end

-- Un tubo e poi un tubo infinito su ogni presa: pieno all'ingresso, vuoto all'uscita.
local function feed(e, fluids_in, fluids_out)
  local ni, no = 0, 0
  for i = 1, e.fluids_count do
    for _, c in pairs(e.get_fluid_box_pipe_connections(i) or {}) do
      local t, f = c.target_position
      local dx, dy = t.x - c.position.x, t.y - c.position.y
      if c.flow_direction == "output" then no = no + 1; f = fluids_out[no] else ni = ni + 1; f = fluids_in[ni] end
      if f then
        put("pipe", t.x, t.y)
        put("infinity-pipe", t.x + dx, t.y + dy).set_infinity_pipe_filter({name = f, percentage = c.flow_direction == "output" and 0 or 1, mode = "exactly"})
      end
    end
  end
end

-- Cella: cassa che rifornisce, braccio, macchina, braccio, cassa che svuota (da ovest a est).
local function cell(name, x, y, half, items, arm, recipe)
  local m = put(name, x, y)
  if recipe then m.set_recipe(recipe) end
  local row = half % 1 == 0 and y + 0.5 or y                 -- macchine 2x2: una delle due file
  if #items > 0 then
    source(x - half - 1.5, row, items)
    local a = put(arm, x - half - 0.5, row, D.west); if arm == "burner-inserter" then a.insert({name = "coal", count = 5}) end
  end
  put(arm == "burner-inserter" and "inserter" or arm, x + half + 0.5, row, D.west); sink(x + half + 1.5, row)
  return m
end

local function grid(y, x0, x1) for x = x0, x1, 16 do put("substation", x, y) end end

-- Pali di una rete separata: si staccano dai pali che non sono del gruppo e si collegano in fila.
local function isolate(poles)
  local mine = {}
  for _, p in pairs(poles) do mine[p.unit_number] = true end
  for _, p in pairs(poles) do
    local c = p.get_wire_connector(W.pole_copper, true)
    for _, k in pairs(c.connections) do
      if not mine[k.target.owner.unit_number] then c.disconnect_from(k.target) end
    end
  end
  for i = 2, #poles do poles[i - 1].get_wire_connector(W.pole_copper, true).connect_to(poles[i].get_wire_connector(W.pole_copper, true)) end
end

-- binari: un pezzo alla volta dal capo del precedente; turn = -1 sinistra, 0 dritto, 1 destra
local function extend(rend, turn)
  for _, x in pairs(rend.get_rail_extensions("rail")) do
    if (x.goal.direction - rend.location.direction + 24) % 16 - 8 == turn then
      local px, py = x.position.x or x.position[1], x.position.y or x.position[2]
      local r = S().find_entity({name = x.name}, {px, py})
      if not (r and r.direction == x.direction) then r = S().create_entity({name = x.name, position = {px, py}, direction = x.direction, force = "player"}) end
      if not r then error("binario non creato in " .. px .. ", " .. py) end
      for _, k in pairs({FRONT, BACK}) do
        local q = r.get_rail_end(k)
        if q.location.position.x == x.goal.position.x and q.location.position.y == x.goal.position.y then return r, q end
      end
    end
  end
  error("nessun prolungamento " .. turn)
end

local function line(q, turns)
  local list = {}
  for _, t in pairs(turns) do
    local r
    r, q = extend(q, t)
    list[#list + 1] = {rail = r, q = q}
  end
  return list, q
end
local function straight(n, t) local o = {}; for k = 1, n do o[k] = t or 0 end; return o end

local function signal(name, q)
  local l = q.out_signal_location
  put(name, l.position.x, l.position.y, l.direction)
end

---------------------------------------------------------------------------
local B = {}

function B.macchine()
  grid(11, 10, 74)
  local e = put("electric-energy-interface", 77, 4); e.electric_buffer_size = 1e10; e.power_production = 1e9
  cell("stone-furnace", 5, 6, 1, {"iron-ore", "coal"}, "burner-inserter")
  cell("steel-furnace", 14, 6, 1, {"iron-ore", "coal"}, "inserter")
  cell("electric-furnace", 23.5, 6.5, 1.5, {"copper-ore"}, "inserter")
  cell("assembling-machine-1", 32.5, 6.5, 1.5, {"iron-plate"}, "inserter", "iron-gear-wheel")
  cell("assembling-machine-2", 41.5, 6.5, 1.5, {"iron-plate", "copper-cable"}, "fast-inserter", "electronic-circuit")
  cell("assembling-machine-3", 50.5, 6.5, 1.5, {"iron-plate", "copper-cable"}, "bulk-inserter", "electronic-circuit")
  local c = cell("centrifuge", 59.5, 6.5, 1.5, {"uranium-ore"}, "inserter", "uranium-processing")
  put("small-lamp", 64.5, 4.5); put("small-lamp", 64.5, 8.5)
  cell("assembling-machine-3", 70.5, 6.5, 1.5, {"plastic-bar", "copper-cable", "electronic-circuit"}, "bulk-inserter", "advanced-circuit")
end

function B.chimica()
  grid(26, 10, 74)
  for i, r in pairs({{"sulfur", {}, {"water", "petroleum-gas"}, {}}, {"plastic-bar", {"coal"}, {"petroleum-gas"}, {}},
                     {"battery", {"iron-plate", "copper-plate"}, {"sulfuric-acid"}, {}}, {"lubricant", {}, {"heavy-oil"}, {"lubricant"}}}) do
    local x = 5.5 + 9 * (i - 1)
    local m
    if r[1] == "lubricant" then m = put("chemical-plant", x, 19.5); m.set_recipe(r[1])
    else m = cell("chemical-plant", x, 19.5, 1.5, r[2], "inserter", r[1]) end
    feed(m, r[3], r[4])
  end
  feed(cell("assembling-machine-2", 41.5, 19.5, 1.5, {"engine-unit", "electronic-circuit"}, "fast-inserter", "electric-engine-unit"), {"lubricant"}, {})
  feed(cell("assembling-machine-3", 50.5, 19.5, 1.5, {"electronic-circuit", "advanced-circuit"}, "bulk-inserter", "processing-unit"), {"sulfuric-acid"}, {})
  for i = 0, 1 do
    local r = put("oil-refinery", 61.5 + 11 * i, 19.5); r.set_recipe("advanced-oil-processing")
    feed(r, {"water", "crude-oil"}, {"heavy-oil", "light-oil", "petroleum-gas"})
  end
end

function B.laboratori()
  grid(41, 10, 74)
  local packs = {"automation-science-pack", "logistic-science-pack", "chemical-science-pack", "production-science-pack", "utility-science-pack", "space-science-pack"}
  for i = 0, 2 do
    local x = 5.5 + 8 * i
    put("lab", x, 32.5); source(x - 3, 32.5, packs); put("fast-inserter", x - 2, 32.5, D.west)
    local b = put("beacon", x, 37.5)
    for _ = 1, 2 do b.get_module_inventory().insert(({"speed-module-3", "efficiency-module-3", "speed-module"})[i + 1]) end
  end
  for i, d in pairs({D.north, D.east, D.south}) do
    local x = 30.5 + 8 * (i - 1)
    S().create_entity({name = "crude-oil", position = {x, 33.5}, amount = 1e7})
    feed(put("pumpjack", x, 33.5, d), {}, {"crude-oil"})
  end
  put("radar", 54.5, 31.5)
  -- serbatoio, pompa, serbatoio
  put("infinity-pipe", 58.5, 31.5).set_infinity_pipe_filter({name = "light-oil", percentage = 1, mode = "exactly"})
  put("storage-tank", 60.5, 32.5); put("pump", 63, 33.5, D.east); put("storage-tank", 65.5, 34.5); put("pump", 68, 35.5, D.east)
  put("storage-tank", 70.5, 36.5)
  put("infinity-pipe", 72.5, 37.5).set_infinity_pipe_filter({name = "light-oil", percentage = 0, mode = "exactly"})
end

function B.nastri()
  grid(54, 10, 74)
  for i, t in pairs({"", "fast-", "express-"}) do
    local ox, oy = 3 + 17 * (i - 1), 45
    local belts = {}
    local function belt(a, b, d) belts[#belts + 1] = put(t .. "transport-belt", ox + a + 0.5, oy + b + 0.5, d) end
    for _, a in pairs({0, 1, 3, 4, 5, 7, 8, 9, 10, 11}) do belt(a, 0, D.east) end
    for a = 3, 5 do belt(a, -1, D.east) end
    put(t .. "splitter", ox + 2.5, oy, D.east); put(t .. "splitter", ox + 6.5, oy, D.east)
    for b = 0, 4 do belt(12, b, D.south); belt(0, b + 1, D.north) end
    for _, a in pairs({12, 11, 10, 3, 2, 1}) do belt(a, 5, D.west) end
    put(t .. "underground-belt", ox + 9.5, oy + 5.5, D.west, {type = "input"}); put(t .. "underground-belt", ox + 4.5, oy + 5.5, D.west, {type = "output"})
    for k, b in pairs(belts) do
      for l = 1, 2 do b.get_transport_line(l).insert_at(0.2, {name = ({"iron-plate", "copper-plate", "electronic-circuit", "iron-gear-wheel"})[(k + l) % 4 + 1]}) end
    end
  end
  for i, n in pairs({"burner-inserter", "inserter", "fast-inserter", "bulk-inserter", "long-handed-inserter"}) do
    local x, r = 56.5 + 4 * (i - 1), n == "long-handed-inserter" and 2 or 1
    source(x, 47.5 - r, {"iron-plate"}); sink(x, 47.5 + r)
    local a = put(n, x, 47.5, D.north); if i == 1 then a.insert({name = "coal", count = 5}); V.burner = a end
  end
end

function B.circuiti()
  -- orologio: A cresce fino a 240 e riparte; le lampade si accendono in fila
  local k = put("constant-combinator", 3.5, 58.5, D.east)
  k.get_control_behavior().get_section(1).set_slot(1, {value = {type = "virtual", name = "signal-A", quality = "normal"}, min = 1})
  local A = {type = "virtual", name = "signal-A"}
  local d = put("decider-combinator", 6, 58.5, D.east)
  d.get_control_behavior().parameters = {conditions = {{first_signal = A, comparator = "<", constant = 240}}, outputs = {{signal = A, copy_count_from_input = true}}}
  local ar = put("arithmetic-combinator", 10, 58.5, D.east)
  ar.get_control_behavior().parameters = {first_signal = A, second_constant = 30, operation = "/", output_signal = {type = "virtual", name = "signal-B"}}
  local sel = put("selector-combinator", 14, 58.5, D.east)
  local function wire(a, ca, b, cb) a.get_wire_connector(ca, true).connect_to(b.get_wire_connector(cb, true)) end
  wire(k, W.circuit_red, d, W.combinator_input_red)
  wire(d, W.combinator_output_red, d, W.combinator_input_red)
  wire(d, W.combinator_output_green, ar, W.combinator_input_green)
  wire(ar, W.combinator_output_green, sel, W.combinator_input_green)
  local prev, pc = ar, W.combinator_output_green
  for i = 0, 7 do
    local l = put("small-lamp", 3.5 + 2 * i, 63.5)
    l.color = ({{1, 0.25, 0.2}, {1, 0.6, 0.1}, {1, 1, 0.2}, {0.3, 1, 0.3}, {0.2, 1, 0.9}, {0.3, 0.5, 1}, {0.7, 0.3, 1}, {1, 1, 1}})[i + 1]
    wire(prev, pc, l, W.circuit_green); prev, pc = l, W.circuit_green
    local cb = l.get_or_create_control_behavior()
    cb.circuit_enable_disable = true
    cb.circuit_condition = {comparator = "=", first_signal = {type = "virtual", name = "signal-B"}, constant = i}
  end
  local p = put("display-panel", 18.5, 58.5); p.display_panel_icon = {type = "item", name = "iron-plate"}; p.display_panel_text = "Vetrina"
  put("programmable-speaker", 20.5, 58.5)
  V.switch = put("power-switch", 20, 63)
end

function B.robot()
  local r = put("roboport", 32, 61); r.insert({name = "logistic-robot", count = 40}); r.insert({name = "construction-robot", count = 10})
  put("roboport", 52, 61).insert({name = "logistic-robot", count = 20})
  V.chests = {}
  for i, n in pairs({"passive-provider-chest", "active-provider-chest", "storage-chest", "buffer-chest", "requester-chest"}) do
    for j, y in pairs({57.5, 65.5}) do
      local x = 36.5 + 2.5 * (i - 1); x = math.floor(x) + 0.5
      local c = put(n, x, y); V.chests[#V.chests + 1] = c
      local want = ({[4] = "copper-plate", [5] = "iron-plate"})[i]
      if want then c.get_requester_point().add_section().set_slot(1, {value = {type = "item", name = want, quality = "normal"}, min = 400}) end
    end
  end
  V.yard = {x = 62.5, y = 58.5, w = 5, h = 3}
end

function B.trivelle()
  grid(68, 10, 74)
  local ground, ore = {}, {{"iron-ore", 1, 71, 10, 78}, {"coal", 13, 71, 22, 78}}
  for _, f in pairs(ore) do
    for x = f[2], f[4] do for y = f[3], f[5] do ground[#ground + 1] = {name = "dirt-4", position = {x, y}} end end
  end
  S().set_tiles(ground)
  for _, f in pairs(ore) do
    for x = f[2], f[4] do for y = f[3], f[5] do S().create_entity({name = f[1], position = {x + 0.5, y + 0.5}, amount = 1e6}) end end
  end
  for x = 1, 10 do put("transport-belt", x + 0.5, 74.5, D.east) end
  put("transport-belt", 11.5, 74.5, D.east); put("fast-inserter", 11.5, 75.5, D.north); sink(11.5, 76.5)
  for i = 0, 2 do
    put("electric-mining-drill", 2.5 + 3 * i, 72.5, D.south); put("electric-mining-drill", 2.5 + 3 * i, 76.5, D.north)
  end
  V.burners = {}
  for i = 0, 1 do
    local b = put("burner-mining-drill", 15 + 4 * i, 75, D.north); b.insert({name = "coal", count = 5}); V.burners[#V.burners + 1] = b
    local p = b.drop_position; sink(math.floor(p.x) + 0.5, math.floor(p.y) + 0.5)
  end
  -- casse in fila: legno, ferro, acciaio, magazzino
  source(26.5, 73.5, {"iron-plate"})
  local x = 27.5
  for _, n in pairs({"wooden-chest", "iron-chest", "steel-chest"}) do put("inserter", x, 73.5, D.west); put(n, x + 1, 73.5); x = x + 2 end
  put("inserter", x, 73.5, D.west); put("warehouse", x + 2, 73.5); put("inserter", x + 4, 73.5, D.west); sink(x + 5, 73.5)
  -- pali di tutti i tipi, con le lampade
  put("big-electric-pole", 44, 74); put("medium-electric-pole", 50.5, 74.5); put("small-electric-pole", 55.5, 74.5); put("small-electric-pole", 60.5, 74.5)
  for _, lx in pairs({50.5, 55.5, 60.5}) do put("small-lamp", lx + 1, 75.5).always_on = true end
end

function B.silo()
  local s = put("rocket-silo", 96.5, 12.5); V.silo = s
  for i, n in pairs({"processing-unit", "low-density-structure", "rocket-fuel"}) do
    source(90.5, 8.5 + 2 * i, {n}); put("bulk-inserter", 91.5, 8.5 + 2 * i, D.west)
  end
  s.get_module_inventory().insert({name = "speed-module-3", count = 4})
  for _, x in pairs({93.5, 96.5, 99.5}) do
    for _, y in pairs({6.5, 18.5}) do put("beacon", x, y).get_module_inventory().insert({name = "speed-module-3", count = 2}) end
  end
  V.pad = put("cargo-landing-pad", 113, 13)
  for _, p in pairs({{89, 6}, {104, 6}, {104, 20}, {89, 20}}) do put("substation", p[1], p[2]) end
end

function B.nucleare()
  local poles, hot = {}, {}
  for _, p in pairs({{93, 37}, {109, 37}, {96, 50}}) do poles[#poles + 1] = put("substation", p[1], p[2]) end
  for i = 0, 3 do
    local x = 96.5 + 3 * i
    hot[#hot + 1] = put("heat-exchanger", x, 44, D.north)
    put("steam-turbine", x, 40.5, D.north); put("steam-turbine", x, 35.5, D.north)
  end
  for x = 94, 108 do hot[#hot + 1] = put("heat-pipe", x + 0.5, 45.5) end
  for y = 46, 52 do hot[#hot + 1] = put("heat-pipe", 108.5, y + 0.5) end
  put("pipe", 94.5, 44.5); put("infinity-pipe", 93.5, 44.5).set_infinity_pipe_filter({name = "water", percentage = 1, mode = "exactly"})
  local r = put("nuclear-reactor", 101.5, 48.5); hot[#hot + 1] = r
  r.insert({name = "uranium-fuel-cell", count = 5})
  source(97.5, 48.5, {"uranium-fuel-cell"}); put("inserter", 98.5, 48.5, D.west); put("inserter", 104.5, 48.5, D.west); sink(105.5, 48.5)
  for _, h in pairs(hot) do h.temperature = 800 end
  local load = put("electric-energy-interface", 113, 36); load.power_production, load.power_usage, load.electric_buffer_size = 0, 7e5, 1e8
  isolate(poles)
end

function B.vapore()
  local water = {}
  for x = 113, 117 do for y = 40, 46 do water[#water + 1] = {name = "water", position = {x, y}} end end
  S().set_tiles(water)
  put("offshore-pump", 115.5, 47.5, D.north)
  put("pipe", 115.5, 48.5); put("pipe", 115.5, 49.5); put("pipe", 116.5, 49.5); put("pipe", 117.5, 49.5); put("pipe", 118.5, 49.5)
  put("boiler", 120.5, 49, D.north).insert({name = "coal", count = 10})
  source(120.5, 51.5, {"coal"}); put("burner-inserter", 120.5, 50.5, D.south).insert({name = "coal", count = 5})
  put("steam-engine", 120.5, 45.5, D.north); put("steam-engine", 120.5, 40.5, D.north)
  local p = put("medium-electric-pole", 123.5, 43.5)
  local load = put("electric-energy-interface", 126, 43); load.power_production, load.power_usage, load.electric_buffer_size = 0, 2.6e4, 1e7
  isolate({p})
end

function B.solare()
  local poles = {put("substation", 108, 59), put("substation", 92, 66)}
  for i = 0, 5 do put("solar-panel", 90.5 + 3 * i, 57.5); put("solar-panel", 90.5 + 3 * i, 60.5) end
  V.accu = {}
  for i = 0, 7 do local a = put("accumulator", 90 + 2 * i, 63); a.energy = 2.5e6; V.accu[#V.accu + 1] = a end
  put("radar", 113.5, 59.5)
  for i = 0, 4 do put("small-lamp", 108.5 + 2 * i, 64.5) end
  isolate(poles)
end

function B.treni()
  -- anello in senso orario: nord verso est, poi est, sud verso ovest (tre vie), ovest
  local first = put("straight-rail", 3, -11, D.east)
  local q = first.get_rail_end(FRONT)
  if q.location.direction ~= D.east then q = first.get_rail_end(BACK) end
  local N, E, SO, O
  N, q = line(q, straight(59)); _, q = line(q, straight(4, 1))
  E, q = line(q, straight(42)); _, q = line(q, straight(4, 1))
  SO, q = line(q, straight(59 + 1)); _, q = line(q, straight(4, 1))
  O, q = line(q, straight(42)); _, q = line(q, straight(4, 1))
  V.closed = S().count_entities_filtered({name = "straight-rail", position = first.position})
  -- scambio a tre vie: i due rami laterali escono dal dritto e ci rientrano
  local tracks = {}
  local join
  for _, t in pairs({-1, 1}) do
    local out, b = line(SO[10].q, {t, t, 0, 0, -t, -t})
    local mid; mid, b = line(b, straight(13))
    local back; back, b = line(b, {-t, -t, 0, 0, t, t})
    tracks[#tracks + 1] = mid
    join = b.location.position
  end
  local mid_x0, mid_x1 = tracks[1][1].rail.position.x, tracks[1][13].rail.position.x
  local mid, last = {}, nil
  for i, p in pairs(SO) do
    if p.rail.position.x <= mid_x0 and p.rail.position.x >= mid_x1 then mid[#mid + 1] = p end
    if p.q.location.position.x == join.x then last = i end
  end
  if not last then error("i rami non rientrano sul dritto: " .. join.x .. ", " .. join.y) end
  tracks[#tracks + 1] = mid
  signal("rail-chain-signal", SO[8].q)
  for k, m in pairs(tracks) do
    signal("rail-signal", m[1].q); signal("rail-chain-signal", m[#m].q)
    local s = m[#m - 1].rail.position
    local st = put("train-stop", s.x, s.y - 2, D.west); st.backer_name = "Centro"; st.trains_limit = 1
    st.color = ({{1, 0.45, 0.1}, {0.15, 0.55, 1}, {0.2, 0.8, 0.3}})[k]
    -- carico del vagone merci dal lato opposto alla fermata
    local e = put("substation", s.x + 5, s.y + 4)
    for i = 0, 2 do put("bulk-inserter", s.x + 9.5 + i, s.y + 1.5, D.south); source(s.x + 9.5 + i, s.y + 2.5, {"iron-plate"}) end
    V.station = V.station or s
    if k == 1 then local g = put("electric-energy-interface", s.x + 1, s.y + 4); g.electric_buffer_size = 1e10; g.power_production = 1e9 end
  end
  signal("rail-signal", SO[last + 2].q)
  for _, a in pairs({{N, 14}, {N, 30}, {N, 46}, {E, 2}, {E, 20}, {E, 38}, {O, 4}, {O, 22}, {O, 40}}) do signal("rail-signal", a[1][a[2]].q) end
  -- fermata nord, con lo scarico
  local s = N[44].rail.position
  local st = put("train-stop", s.x, s.y + 2, D.east); st.backer_name = "Nord"; st.color = {0.8, 0.8, 0.85}
  put("substation", s.x - 5, s.y - 4); put("electric-energy-interface", s.x - 1, s.y - 4).power_production = 1e9
  for i = 0, 2 do put("bulk-inserter", s.x - 9.5 - i, s.y - 1.5, D.south); sink(s.x - 9.5 - i, s.y - 2.5) end
  -- tre treni
  V.locos = {}
  for k, a in pairs({N[12], N[28], N[42]}) do
    local x, y = a.rail.position.x - 4, a.rail.position.y
    local lo = put("locomotive", x, y, D.east); lo.insert({name = "nuclear-fuel", count = 3})
    for i, n in pairs(({{"cargo-wagon", "fluid-wagon"}, {"cargo-wagon", "cargo-wagon"}, {"cargo-wagon", "fluid-wagon"}})[k]) do put(n, x - 7 * i, y, D.east) end
    local t = lo.train
    t.schedule = {current = 1, records = {{station = "Nord", wait_conditions = {{type = "time", compare_type = "and", ticks = 240}}},
                                          {station = "Centro", wait_conditions = {{type = "time", compare_type = "and", ticks = 1500}}}}}
    t.manual_mode = false
    V.locos[k] = lo
  end
end

-- Suoli: i terreni naturali, i pavimenti con strisce e colori, un lago con i moli. A ovest delle altre zone.
function B.suoli()
  local s, t, x0 = S(), {}, -46
  local area = {{x0 - 2, 0}, {-14, 60}}                       -- a destra passa la monorotaia
  local n = s.count_entities_filtered({area = area, force = "player"})
  if n > 0 then error("zona occupata da " .. n .. " strutture") end
  for _, e in pairs(s.find_entities_filtered({area = area})) do if e.type ~= "character" then e.destroy() end end
  for x = x0 - 2, -15 do for y = 0, 59 do t[#t + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(t); t = {}
  local function fill(name, x, y, w, h) for i = 0, w - 1 do for j = 0, h - 1 do t[#t + 1] = {name = name, position = {x0 + x + i, y + j}} end end end
  local function text(str, x, y) rendering.draw_text({text = str, surface = s, target = {x0 + x, y}, color = {1, 0.62, 0.25}, scale = 2}) end
  for k, name in pairs({"grass-1", "grass-2", "grass-3", "grass-4", "dry-dirt", "dirt-1", "dirt-2", "dirt-3", "dirt-4", "dirt-5", "dirt-6", "dirt-7",
                        "sand-1", "sand-2", "sand-3", "red-desert-0", "red-desert-1", "red-desert-2", "red-desert-3", "landfill"}) do
    fill(name, (k - 1) % 5 * 6, 2 + math.floor((k - 1) / 5) * 5, 6, 5)
  end
  for k, m in pairs({{"stone-path"}, {"concrete", "hazard-concrete"}, {"refined-concrete", "refined-hazard-concrete"}}) do
    local x = (k - 1) * 10
    fill(m[1], x, 25, 9, 9); fill("grass-1", x + 6, 25, 3, 2); fill("grass-1", x + 2, 31, 1, 1)
    if m[2] then fill(m[2] .. "-left", x, 25, 6, 2); fill(m[2] .. "-right", x + 5, 29, 3, 3) end
    fill("water", x, 41, 10, 14); fill(m[1], x + 2, 39, 4, 8); fill(m[1], x + 6, 43, 2, 4); fill(m[1], x + 3, 50, 3, 2)
  end
  for k, c in pairs({"red", "orange", "yellow", "acid", "green", "cyan", "blue", "purple", "pink", "brown"}) do fill(c .. "-refined-concrete", (k - 1) * 3, 36, 2, 2) end
  s.set_tiles(t)
  s.destroy_decoratives({area = area})
  text("Terreni naturali e discarica", 0, 0.7); text("Pietra, cemento, raffinato", 0, 23.4)
end

-- Connettori dei circuiti: tutto collegato con filo rosso e verde. keep() accende e spegne il segnale A: meta delle
-- strutture lavora con A = 0, meta con A = 2 (1 per filo), quindi le spie si scambiano. A sud dei suoli.
function B.connettori()
  local s, t, x0, y0 = S(), {}, -46, 64
  local area = {{x0 - 2, y0 - 2}, {-14, y0 + 52}}
  local n = s.count_entities_filtered({area = area, force = "player"})
  if n > 0 then error("zona occupata da " .. n .. " strutture") end
  for _, e in pairs(s.find_entities_filtered({area = area})) do if e.type ~= "character" then e.destroy() end end
  for x = x0 - 2, -15 do for y = y0 - 2, y0 + 51 do t[#t + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(t)
  s.destroy_decoratives({area = area})
  local function text(str, y) rendering.draw_text({text = str, surface = s, target = {x0, y0 + y}, color = {1, 0.62, 0.25}, scale = 2}) end
  local count = 0
  local function join(a, b) for _, w in pairs({W.circuit_red, W.circuit_green}) do a.get_wire_connector(w, true).connect_to(b.get_wire_connector(w, true)) end end
  local function control(e)
    count = count + 1
    local b = e.get_or_create_control_behavior()
    if not b then return end
    for _, f in pairs({"read_contents", "circuit_read_hand_contents"}) do pcall(function() b[f] = true end) end
    pcall(function()
      b.circuit_enable_disable = true
      b.circuit_condition = {comparator = "=", first_signal = {type = "virtual", name = "signal-A"}, constant = count % 2 * 2}      -- 1 su ciascuno dei due fili
    end)
  end
  V.signals = {}
  local function clock(x, y)
    local c = put("constant-combinator", x0 + x, y0 + y)
    c.get_or_create_control_behavior().get_section(1).set_slot(1, {value = {type = "virtual", name = "signal-A", quality = "normal"}, min = 1})
    V.signals[#V.signals + 1] = c
    return c
  end
  put("electric-energy-interface", x0 + 29, y0 + 17)

  text("Casse", -1.3)
  local prev = clock(0.5, 2.5)
  for k, name in pairs({"wooden-chest", "iron-chest", "steel-chest", "passive-provider-chest", "active-provider-chest", "storage-chest", "buffer-chest",
                        "requester-chest", "warehouse"}) do
    local c = put(name, x0 + 0.5 + k * 2.5 - (k * 2.5) % 1 + (k == 9 and 1 or 0), y0 + 1.5); c.insert({name = "iron-plate", count = 50})
    join(prev, c); prev = c
  end

  text("Nastri pieni: dritti e curve", 3.7)
  for k, tier in pairs({"", "fast-", "express-"}) do                                  -- tre anelli 7x4 in senso orario
    local x, y, ring, belt = x0 + (k - 1) * 10 + 0.5, y0 + 5.5, {}, tier .. "transport-belt"
    for i = 0, 5 do ring[#ring + 1] = {x + i, y, D.east} end
    for i = 0, 2 do ring[#ring + 1] = {x + 6, y + i, D.south} end
    for i = 0, 5 do ring[#ring + 1] = {x + 6 - i, y + 3, D.west} end
    for i = 0, 2 do ring[#ring + 1] = {x, y + 3 - i, D.north} end
    for i, b in pairs(ring) do ring[i] = put(belt, b[1], b[2], b[3]) end
    for i, b in pairs(ring) do
      for l = 1, 2 do for _, q in pairs({0.1, 0.4, 0.7}) do b.get_transport_line(l).insert_at(q, {name = l == 1 and "iron-plate" or "copper-plate"}) end end
    end
    local last = clock((k - 1) * 10 + 3.5, 7)
    for _, i in pairs({1, 4, 7, 9, 10, 13, 16, 18}) do                                  -- lettura soltanto: l'anello non si ferma
      local b = ring[i].get_or_create_control_behavior()
      b.read_contents = true
      join(last, ring[i]); last = ring[i]
    end
  end

  text("Inserter affiancati", 10.7)
  prev = clock(0.5, 13.5)
  for k = 0, 13 do
    local name = ({"inserter", "fast-inserter", "bulk-inserter", "burner-inserter"})[k % 4 + 1]
    source(x0 + 2.5 + k, y0 + 12.5, {"iron-plate"}); sink(x0 + 2.5 + k, y0 + 14.5)
    local e = put(name, x0 + 2.5 + k, y0 + 13.5, D.north)
    if name == "burner-inserter" then e.insert({name = "coal", count = 2}) end
    control(e); join(prev, e); prev = e
  end
  for k, d in pairs({D.north, D.east, D.south, D.west}) do
    local e = put("long-handed-inserter", x0 + 17 + k * 2.5 - (k * 2.5) % 1 + 0.5, y0 + 13.5, d)
    control(e); join(prev, e); prev = e
  end
  put("substation", x0 + 8, y0 + 17); put("substation", x0 + 22, y0 + 17)

  text("Macchine", 17.2)
  local rows = {
    {"assembling-machine-1", "assembling-machine-2", "assembling-machine-3", "chemical-plant", "centrifuge", "lab"},
    {"stone-furnace", "steel-furnace", "electric-furnace", "accumulator", "radar", "storage-tank"},
    {"electric-mining-drill", "burner-mining-drill", "pumpjack", "pump", "splitter", "programmable-speaker"},
    {{"boiler", D.north}, {"boiler", D.east}, {"boiler", D.south}, {"heat-exchanger", D.north}, {"heat-exchanger", D.east}, {"heat-exchanger", D.south}},
  }
  for j, list in pairs(rows) do
    local y = y0 + 20 + (j - 1) * 5
    prev = clock(0.5, 20 + (j - 1) * 5 + 2.5)
    for k, n in pairs(list) do
      local name, d = type(n) == "table" and n[1] or n, type(n) == "table" and n[2] or D.north
      local q, x = prototypes.entity[name], x0 + (k - 1) * 5 + 2
      local w, h = q.tile_width, q.tile_height
      if d == D.east then w, h = h, w end
      x, y = math.floor(x) + (w % 2) / 2 + 0.0, y0 + 20 + (j - 1) * 5 + (h % 2) / 2
      if q.type == "mining-drill" then
        if name == "pumpjack" then s.create_entity({name = "crude-oil", position = {x, y}, amount = 3e6})
        else for a = -1, 1 do for b = -1, 1 do s.create_entity({name = "iron-ore", position = {x + a, y + b}, amount = 1e6}) end end end
      end
      local e = put(name, x, y, d)
      if e.get_fuel_inventory() then e.insert({name = "coal", count = 20}) end
      control(e); join(prev, e); prev = e
    end
    if j % 2 == 1 then for _, x in pairs({5, 15, 25}) do put("substation", x0 + x, y0 + 20 + (j - 1) * 5 + 3) end end
  end

  text("Grandi", 38.2)
  prev = clock(0.5, 46.5)
  for k, n in pairs({{"oil-refinery", 4.5}, {"roboport", 12}, {"nuclear-reactor", 19.5}}) do
    local e = put(n[1], x0 + n[2], y0 + 42 + (n[1] == "roboport" and 0 or 0.5))
    control(e); join(prev, e); prev = e
  end
  put("substation", x0 + 8, y0 + 46)
end

---------------------------------------------------------------------------
function V.build()
  local s, box = S(), {{-40, -40}, {170, 140}}
  s.request_to_generate_chunks({64, 48}, 5); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities_filtered({area = box})) do if e.type ~= "character" then e.destroy() end end
  local tiles = {}
  for x = -40, 169 do for y = -40, 139 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  tiles = {}
  for _, z in pairs(V.zones) do
    local b = z[4]
    if b then for x = b[1], b[3] do for y = b[2], b[4] do
      local edge = x == b[1] or x == b[3] or y == b[2] or y == b[4]
      tiles[#tiles + 1] = {name = edge and "refined-concrete" or "concrete", position = {x, y}}
    end end end
  end
  s.set_tiles(tiles)
  s.destroy_decoratives({area = {{0, 0}, {130, 80}}})
  local f = game.forces.player
  f.research_all_technologies()
  f.chart(s, box)
  for _, n in pairs({"macchine", "chimica", "laboratori", "nastri", "circuiti", "robot", "trivelle", "silo", "nucleare", "vapore", "solare", "treni", "suoli", "connettori"}) do
    try(n, B[n])
  end
  for _, z in pairs(V.zones) do
    if z[4] then rendering.draw_text({text = z[1], surface = s, target = {z[4][1] + 0.5, z[4][2] - 1.1}, color = {1, 0.62, 0.25}, scale = 2}) end
    f.add_chart_tag(s, {position = {z[2], z[3]}, text = z[1]})
  end
  storage.v = {burner = V.burner, burners = V.burners, switch = V.switch, chests = V.chests, yard = V.yard, silo = V.silo, pad = V.pad, locos = V.locos, accu = V.accu, signals = V.signals, launches = 0}
end

-- Ogni due secondi: quello che le casse infinite non fanno.
function V.keep()
  local v, f = storage.v, game.forces.player
  if not v then return end
  if not f.current_research then f.add_research("mining-productivity-4") end
  for _, b in pairs(v.burners or {}) do if b.valid and b.get_fuel_inventory().get_item_count() < 3 then b.insert({name = "coal", count = 5}) end end
  for _, b in pairs(S().find_entities_filtered({name = "burner-inserter"})) do if b.get_fuel_inventory().is_empty() then b.insert({name = "coal", count = 2}) end end
  for _, l in pairs(v.locos or {}) do if l.valid and l.get_fuel_inventory().get_item_count() < 2 then l.insert({name = "nuclear-fuel", count = 1}) end end
  for _, c in pairs(v.signals or {}) do
    if c.valid and game.tick % 240 == 0 then local b = c.get_or_create_control_behavior(); b.enabled = not b.enabled end
  end
  if v.switch and v.switch.valid and game.tick % 240 == 0 then v.switch.power_switch_state = not v.switch.power_switch_state end
  -- casse logistiche: chi da resta pieno, chi riceve si svuota
  for _, c in pairs(v.chests or {}) do
    if c.valid then
      local inv = c.get_inventory(defines.inventory.chest)
      if c.name == "passive-provider-chest" then
        for _, n in pairs({"iron-plate", "copper-plate", "stone-wall"}) do local k = 200 - inv.get_item_count(n); if k > 0 then inv.insert({name = n, count = k}) end end
      elseif c.name == "active-provider-chest" then
        if inv.get_item_count() < 20 then inv.insert({name = "electronic-circuit", count = 60}) end
      elseif inv.get_item_count() > 100 then inv.clear() end
    end
  end
  -- cantiere: i robot costruiscono un blocco di muri, poi lo smontano
  local y = v.yard
  if y then
    local area = {{y.x - 0.5, y.y - 0.5}, {y.x + y.w, y.y + y.h}}
    local walls, ghosts = S().find_entities_filtered({area = area, name = "stone-wall"}), S().count_entities_filtered({area = area, name = "entity-ghost"})
    if #walls == 0 and ghosts == 0 then
      for i = 0, y.w - 1 do for j = 0, y.h - 1 do
        S().create_entity({name = "entity-ghost", inner_name = "stone-wall", position = {y.x + i, y.y + j}, force = "player", expires = false})
      end end
    elseif #walls == y.w * y.h then for _, w in pairs(walls) do w.order_deconstruction("player") end end
  end
  -- razzo: appena e pronto, satellite a bordo e via
  local s = v.silo
  if s and s.valid and s.rocket_silo_status == defines.rocket_silo_status.rocket_ready then
    local inv = s.get_inventory(defines.inventory.rocket_silo_rocket)
    if inv and inv.is_empty() then inv.insert("satellite") end
    if s.launch_rocket() then v.launches = v.launches + 1 end
  end
  if v.pad and v.pad.valid then
    local inv = v.pad.get_inventory(defines.inventory.cargo_landing_pad_main)
    if inv and inv.get_item_count() > 3000 then inv.clear() end
  end
end

-- Pannello per saltare da una zona all'altra.
function V.gui(p)
  local g = p.gui.left.add({type = "frame", name = "vetrina", caption = "Vetrina", direction = "vertical"})
  for i, z in pairs(V.zones) do g.add({type = "button", name = "vetrina-" .. i, caption = z[1], style = "list_box_item"}).style.horizontally_stretchable = true end
end

function V.on_click(e)
  local i = e.element.valid and tonumber(e.element.name:match("^vetrina%-(%d+)$"))
  if i then game.get_player(e.player_index).teleport({V.zones[i][2], V.zones[i][3]}) end
end

local KIT = {{"small-electric-pole", 50}, {"medium-electric-pole", 50}, {"big-electric-pole", 50}, {"substation", 20},
  {"assembling-machine-1", 20}, {"assembling-machine-2", 20}, {"assembling-machine-3", 20}, {"inserter", 50}, {"fast-inserter", 50},
  {"transport-belt", 200}, {"underground-belt", 50}, {"splitter", 50}, {"warehouse", 10}, {"pipe", 100}, {"pipe-to-ground", 20},
  {"storage-tank", 10}, {"pump", 10}, {"rail", 200}, {"rail-signal", 50}, {"rail-chain-signal", 50}, {"train-stop", 10},
  {"stone-brick", 200}, {"concrete", 200}, {"hazard-concrete", 100}, {"refined-concrete", 200}, {"refined-hazard-concrete", 100}, {"landfill", 100},
  {"locomotive", 5}, {"cargo-wagon", 5}, {"fluid-wagon", 5}, {"coal", 100}}

function V.start(p)
  V.build()
  for _, it in pairs(KIT) do try("inventario " .. it[1], function() p.insert({name = it[1], count = it[2]}) end) end
  try("pannello", function() V.gui(p) end)
  try("camera", function() p.teleport({-31, 76}); p.zoom = 1 end)
  p.print("Vetrina: tutto al lavoro. WASD per muoversi, rotella per lo zoom, pannello a sinistra per cambiare zona.")
  for _, err in pairs(V.errors) do p.print("[errore] " .. err) end
end

return V
