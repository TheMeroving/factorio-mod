-- Prova delle entita in metallo (lotti 1-4): ogni zona mette in campo una famiglia con tutti i
-- versi, i tubi sulle prese e le macchine in funzione. Scatti di giorno, di notte e a distanza
-- di pochi tick (animazioni) in script-output/metal-check/; report.txt con lo stato.

local D = defines.direction
local DIRS = {D.north, D.east, D.south, D.west}
local ZONES, CHECKS = {}, {}

local function S() return game.surfaces[1] end

local function put(name, x, y, dir, extra)
  local def = {name = name, position = {x, y}, direction = dir, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do def[k] = v end
  local e = S().create_entity(def)
  if not e then error("non creato: " .. name) end
  storage.all[#storage.all + 1] = e
  return e
end

-- Due tubi su ogni presa di ogni fluidbox, dove il gioco dice che sta il collegamento.
local function pipes(e, n)
  for i = 1, e.fluids_count do
    for _, c in pairs(e.get_fluid_box_pipe_connections(i) or {}) do
      local dx, dy = c.target_position.x - c.position.x, c.target_position.y - c.position.y
      for k = 0, (n or 2) - 1 do
        local p = {c.target_position.x + dx * k, c.target_position.y + dy * k}
        if S().can_place_entity({name = "pipe", position = p, force = "player"}) then put("pipe", p[1], p[2]) end
      end
    end
  end
end

local function power(x, y)
  put("electric-energy-interface", x, y).electric_buffer_size = 1e10
  put("substation", x + 2, y)
end

-- lotto 1 ---------------------------------------------------------------
ZONES.energia = {x = 0, y = 0, w = 46, h = 30, build = function(x, y)
  -- qui l'interfaccia consuma: fanno corrente turbine, pannelli e accumulatori
  local load = put("electric-energy-interface", x + 40, y + 2)
  load.power_production, load.power_usage, load.electric_buffer_size = 0, 1.5e5, 1e7
  put("substation", x + 34, y + 2); put("substation", x + 24, y + 1); put("substation", x + 12, y + 7)
  put("solar-panel", x + 1.5, y + 1.5); put("solar-panel", x + 4.5, y + 1.5); put("solar-panel", x + 1.5, y + 4.5); put("solar-panel", x + 4.5, y + 4.5)
  for k = 0, 3 do put("accumulator", x + 9 + (k % 2) * 2, y + 2 + math.floor(k / 2) * 2).energy = 5e6 end
  for k, d in pairs({D.north, D.east}) do
    local t = put("steam-turbine", x + 18.5 + (k - 1) * 8, y + 5.5, d); pipes(t)
    t.insert_fluid({name = "steam", amount = 1000, temperature = 500})
  end
  for k, d in pairs(DIRS) do
    local px, py = x + 3 + (k - 1) * 8, y + 16
    if k % 2 == 1 then px, py = px + 0.5, py else px, py = px, py + 0.5 end
    local b = put("heat-exchanger", px, py, d); pipes(b); storage.hot[#storage.hot + 1] = b
  end
  local r = put("nuclear-reactor", x + 37.5, y + 16.5); storage.hot[#storage.hot + 1] = r
  for _, p in pairs({{-2, 3}, {0, 3}, {2, 3}, {-2, 4}, {0, 4}, {2, 4}, {-1, 4}, {1, 4}, {0, 5}, {-3, 0}, {-4, 0}, {3, 0}, {4, 0}, {4, 1}, {4, -1}}) do
    storage.hot[#storage.hot + 1] = put("heat-pipe", r.position.x + p[1], r.position.y + p[2])
  end
  for i = 0, 5 do for j = 0, 3 do
    if i % 2 == 0 or j % 3 == 0 then storage.hot[#storage.hot + 1] = put("heat-pipe", x + 2.5 + i, y + 23.5 + j) end
  end end
  for i = 0, 4 do put("heat-pipe", x + 11.5 + i, y + 24.5) end
end}

ZONES.fluidi = {x = 0, y = 40, w = 50, h = 34, build = function(x, y)
  power(x + 46, y + 2); put("substation", x + 24, y + 16); put("substation", x + 8, y + 16); put("substation", x + 40, y + 16)
  put("substation", x + 6, y + 6); put("substation", x + 18, y + 6); put("substation", x + 37, y + 7); put("substation", x + 6, y + 33); put("substation", x + 18, y + 33)
  for k, d in pairs(DIRS) do
    local px, py = x + 2 + (k - 1) * 5, y + 3
    if k % 2 == 1 then px = px + 0.5 else py = py + 0.5 end
    local p = put("pump", px, py, d)
    for _, c in pairs(p.get_fluid_box_pipe_connections(1)) do
      local q = put("infinity-pipe", c.target_position.x, c.target_position.y)
      q.set_infinity_pipe_filter({name = "water", percentage = c.flow_direction == "input" and 1 or 0, mode = "exactly"})
    end
    for m = 0, 1 do
      local ox, oy = x + 2.5 + (k - 1) * 6, y + 9.5 + m * 18
      S().create_entity({name = "crude-oil", position = {ox, oy}, amount = 1e6})
      pipes(put("pumpjack", ox, oy, d, {mirror = m == 1}))
    end
    local c = put("chemical-plant", x + 28.5 + (k - 1) * 6 - (k > 2 and 12 or 0), y + (k > 2 and 12.5 or 4.5), d)
    c.set_recipe("sulfur"); pipes(c); c.insert_fluid({name = "water", amount = 100}); c.insert_fluid({name = "petroleum-gas", amount = 100})
    local r = put("oil-refinery", x + 4.5 + (k - 1) * 10, y + 20.5, d)
    r.set_recipe("advanced-oil-processing"); pipes(r, 1)
    r.insert_fluid({name = "water", amount = 500}); r.insert_fluid({name = "crude-oil", amount = 1000})
  end
end}

-- lotto 2 ---------------------------------------------------------------
ZONES.macchine = {x = 60, y = 0, w = 40, h = 24, build = function(x, y)
  power(x + 36, y + 2); put("substation", x + 10, y + 10); put("substation", x + 26, y + 10)
  for k = 0, 1 do
    local f = put("steel-furnace", x + 2 + k * 3, y + 3); f.insert({name = "coal", count = 50}); if k == 0 then f.insert({name = "iron-ore", count = 50}) end
    f = put("electric-furnace", x + 10.5 + k * 4, y + 3.5); if k == 0 then f.insert({name = "iron-ore", count = 50}) end
    f = put("centrifuge", x + 19.5 + k * 4, y + 3.5); f.set_recipe("uranium-processing"); if k == 0 then f.insert({name = "uranium-ore", count = 50}) end
    f = put("lab", x + 28.5 + k * 4, y + 3.5); if k == 0 then f.insert({name = "automation-science-pack", count = 50}) end
  end
  game.forces.player.technologies["automation"].researched = false; game.forces.player.add_research("automation")
  put("radar", x + 3.5, y + 15.5); put("radar", x + 8.5, y + 15.5)
  for k, mods in pairs({{}, {"speed-module-3", "speed-module-3"}, {"efficiency-module", "productivity-module"}}) do
    local b = put("beacon", x + 10.5 + k * 4, y + 15.5)
    for _, n in pairs(mods) do b.get_module_inventory().insert(n) end
  end
  for k = 0, 3 do
    local l = put("small-lamp", x + 28.5 + k * 2, y + 14.5); l.always_on = true
    if k > 0 then l.color = ({{1, 0.2, 0.2}, {0.2, 1, 0.2}, {0.3, 0.4, 1}})[k]; end
  end
end}

ZONES.grandi = {x = 60, y = 40, w = 46, h = 26, build = function(x, y)
  power(x + 42, y + 2); put("substation", x + 28, y + 2); put("substation", x + 11, y + 1)
  local r = put("roboport", x + 4, y + 6); r.insert({name = "construction-robot", count = 20}); r.insert({name = "logistic-robot", count = 20})
  put("roboport", x + 9, y + 6)
  storage.silo = put("rocket-silo", x + 18.5, y + 9.5)
  if prototypes.entity["cargo-landing-pad"] then put("cargo-landing-pad", x + 34, y + 11) end
end}

-- lotto 3 ---------------------------------------------------------------
ZONES.circuiti = {x = 0, y = 85, w = 40, h = 18, build = function(x, y)
  power(x + 36, y + 2); put("substation", x + 8, y + 9); put("substation", x + 24, y + 9)
  local W = defines.wire_connector_id
  for k, d in pairs(DIRS) do
    local function two(n, j)
      local px, py = x + 2 + (k - 1) * 3, y + 2 + (j - 1) * 3
      if k % 2 == 1 then px = px + 0.5 else py = py + 0.5 end
      return put(n, px, py, d)
    end
    local a = two("arithmetic-combinator", 1); a.get_control_behavior().parameters = {first_signal = {type = "virtual", name = "signal-A"}, second_constant = 2, operation = ({"+", "-", "*", "/"})[k], output_signal = {type = "virtual", name = "signal-B"}}
    local b = two("decider-combinator", 2)
    two("selector-combinator", 3)
    local c = put("constant-combinator", x + 14.5 + k * 2, y + 2.5, d)
    c.get_control_behavior().get_section(1).set_slot(1, {value = {type = "virtual", name = "signal-A", quality = "normal"}, min = 5})
    c.get_wire_connector(W.circuit_red, true).connect_to(a.get_wire_connector(W.combinator_input_red, true))
    a.get_wire_connector(W.combinator_output_green, true).connect_to(b.get_wire_connector(W.combinator_input_green, true))
    local p = put("display-panel", x + 14.5 + k * 2, y + 5.5, d); p.display_panel_icon = {type = "item", name = "iron-plate"}; p.display_panel_text = "Ferro"; p.display_panel_always_show = k == 1
  end
  local sw = put("power-switch", x + 28, y + 3); sw.power_switch_state = true
  put("power-switch", x + 31, y + 3)
  put("programmable-speaker", x + 28.5, y + 6.5)
  local pl, pr = put("medium-electric-pole", x + 26.5, y + 1.5), put("medium-electric-pole", x + 29.5, y + 1.5)
  sw.get_wire_connector(W.power_switch_left_copper, true).connect_to(pl.get_wire_connector(W.pole_copper, true))
  sw.get_wire_connector(W.power_switch_right_copper, true).connect_to(pr.get_wire_connector(W.pole_copper, true))
  for k, n in pairs({"passive-provider-chest", "active-provider-chest", "storage-chest", "buffer-chest", "requester-chest"}) do put(n, x + 1.5 + k * 2, y + 13.5) end
end}

ZONES.nastri = {x = 60, y = 85, w = 46, h = 34, build = function(x, y)
  power(x + 42, y + 2)
  for i = 0, 4 do put("substation", x + 4 + i * 9, y + 17); put("substation", x + 4 + i * 9, y + 34) end
  for i, t in pairs({"", "fast-", "express-"}) do
    local ox, oy = x + (i - 1) * 14, y
    local function belt(a, b, d) return put(t .. "transport-belt", ox + a + 0.5, oy + b + 0.5, d) end
    for k = 0, 3 do belt(k, 0, D.east); belt(4, k, D.south); belt(k + 1, 4, D.west); belt(0, k + 1, D.north) end      -- anello
    S().find_entity(t .. "transport-belt", {ox + 1.5, oy + 0.5}).get_transport_line(1).insert_at_back({name = "iron-plate"})
    for k = 0, 3 do S().find_entity(t .. "transport-belt", {ox + 1.5 + (k % 3), oy + 0.5}).get_transport_line(1 + k % 2).insert_at(0.5, {name = "copper-plate"}) end
    for k, d in pairs(DIRS) do                                                                                        -- smistatori e tunnel
      local v = k % 2 == 1
      local sx, sy = ox + 1 + (k - 1) * 3, oy + 8
      put(t .. "splitter", v and sx or sx - 0.5, v and sy + 0.5 or sy + 1, d)
      local f = {[D.north] = {0, -1}, [D.east] = {1, 0}, [D.south] = {0, 1}, [D.west] = {-1, 0}}
      local ux, uy = ox + 2.5 + ((k - 1) % 2) * 6, oy + 11.5 + math.floor((k - 1) / 2) * 3
      put(t .. "underground-belt", ux, uy, d, {type = "input"})
      put(t .. "underground-belt", ux + f[d][1] * 2 , uy + f[d][2] * 0 + (v and 0 or 0) + (v and f[d][2] * 2 or 0), d, {type = "output"})
    end
  end
  for i, n in pairs({"burner-inserter", "inserter", "long-handed-inserter", "fast-inserter", "bulk-inserter"}) do
    for k, d in pairs(DIRS) do
      local ix, iy, r = x + 3.5 + (i - 1) * 8 + (k > 2 and 0 or 0), y + 20.5, n == "long-handed-inserter" and 2 or 1
      ix = ix + ((k - 1) % 2) * 4; iy = iy + math.floor((k - 1) / 2) * 4
      local v = {[D.north] = {0, -1}, [D.east] = {1, 0}, [D.south] = {0, 1}, [D.west] = {-1, 0}}
      if r == 1 or k < 3 then
        local c = put("iron-chest", ix + v[d][1] * r, iy + v[d][2] * r); c.insert({name = "iron-plate", count = 400})
      end
      local e = put(n, ix, iy, d); if n == "burner-inserter" then e.insert({name = "coal", count = 5}) end
    end
  end
  for lv = 1, 3 do
    for k, d in pairs(DIRS) do
      if lv > 1 or k == 1 then
        local a = put("assembling-machine-" .. lv, x + 2.5 + (lv == 1 and 0 or (lv - 2) * 20 + 5 * k - 0), y + 30.5, d)
        if lv == 1 then a.set_recipe("iron-gear-wheel"); a.insert({name = "iron-plate", count = 40})
        else a.set_recipe("electric-engine-unit"); a.direction = d; pipes(a, 1); a.insert_fluid({name = "lubricant", amount = 60})
          a.insert({name = "engine-unit", count = 3}); a.insert({name = "electronic-circuit", count = 6}) end
      end
    end
  end
end}

-- lotto 4 ---------------------------------------------------------------
-- Binari posati un pezzo alla volta dal capo del precedente: turn = -1 sinistra, 0 dritto, 1 destra.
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

ZONES.treni = {x = 0, y = 125, w = 112, h = 62, build = function(x, y)
  power(x + 2, y + 2)
  -- anello grande: otto tratti dritti in tutti i versi dritti e mezzi diagonali
  local turns = {}
  for k = 1, 16 do for j = 1, 2 do turns[#turns + 1] = 0 end; turns[#turns + 1] = 1 end
  local big = route(x + 31, y + 3, D.east, turns)
  for k = 1, 16, 2 do
    local r = big[(k - 1) * 3 + 2]
    local l = r.get_rail_end(defines.rail_direction.front).location
    local o = l.direction / 16
    local e = S().create_entity({name = ({"locomotive", "cargo-wagon", "fluid-wagon"})[(k + 1) / 2 % 3 + 1], position = r.position, orientation = o, direction = l.direction, force = "player"})
    if e then storage.all[#storage.all + 1] = e; if e.type == "locomotive" then e.insert({name = "coal", count = 50}) end end
  end
  -- scambi e incrocio
  local base = route(x + 69, y + 15, D.east, {0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0})
  for _, t in pairs({-1, 1}) do
    local q = base[3].get_rail_end(defines.rail_direction.front)
    for k = 1, 4 do _, q = extend(q, k <= 2 and t or 0) end
    for k = 1, 2 do _, q = extend(q, -t) end
  end
  route(x + 93, y + 23, D.north, {0, 0, 0, 0, 0, 0, 0, 0})
  -- segnali nei due sensi lungo la base, di tutti e due i tipi
  for k, n in pairs({"rail-signal", "rail-chain-signal", "rail-signal", "rail-chain-signal"}) do
    for _, dir in pairs({"out_signal_location", "in_signal_location"}) do
      local l = base[8 + k * 2 - 2].get_rail_end(defines.rail_direction.front)[dir]
      if l then put(n, l.position.x, l.position.y, l.direction) end
    end
  end
  -- fermate nei quattro versi con un treno in sosta
  for k, d in pairs(DIRS) do
    local ox, oy = x + 71 + (k - 1) * 11, y + 43
    local v = k % 2 == 1
    local n = v and 14 or 4
    for i = 0, (v and 11 or 4) do put("straight-rail", v and ox or ox - 4 + i * 2, v and oy - 12 + i * 2 or oy, d) end
    local f = ({{2, -8}, {4, 2}, {-2, 8}, {-4, -2}})[k]
    local st = put("train-stop", ox + f[1], oy + f[2], d); st.backer_name = "Prova " .. k
    if k > 1 then st.color = ({nil, {0.1, 0.5, 1}, {0.2, 0.8, 0.2}, {1, 0.8, 0}})[k] end
  end
  -- treno vero: locomotiva, merci e cisterna fermi alla fermata nord, porte aperte
  local rx, ry = x + 71, y + 43
  local lo = put("locomotive", rx, ry - 5, D.north); lo.insert({name = "coal", count = 50})
  put("cargo-wagon", rx, ry + 2, D.north); put("fluid-wagon", rx, ry + 8.8, D.north)
  local t = lo.train
  t.schedule = {current = 1, records = {{station = "Prova 1", wait_conditions = {{type = "inactivity", compare_type = "and", ticks = 60000}}}}}
  t.manual_mode = false
  storage.train = t
end}

-- ------------------------------------------------------------------------
local function shot(path, z, res, zoom, daytime)
  game.take_screenshot({surface = S(), position = {z.x + z.w / 2, z.y + z.h / 2}, resolution = res or {z.w * 32 * 1.5, z.h * 32 * 1.5},
    zoom = zoom or 1.5, daytime = daytime or 0, path = "metal-check/" .. path, show_entity_info = false, force_render = true})
end

local function start()
  storage.all, storage.hot = {}, {}
  local s = S()
  s.request_to_generate_chunks({90, 90}, 8); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities_filtered({area = {{-20, -20}, {220, 220}}})) do if e.type ~= "character" then e.destroy() end end
  local tiles = {}
  for x = -10, 200 do for y = -10, 200 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  game.forces.player.research_all_technologies()
  local out = {}
  for name, z in pairs(ZONES) do
    local ok, err = pcall(z.build, z.x, z.y)
    out[#out + 1] = name .. ": " .. (ok and "ok" or err)
  end
  helpers.write_file("metal-check/report.txt", table.concat(out, "\n") .. "\n", false)
  storage.t0 = game.tick
end

script.on_event(defines.events.on_player_created, start)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t == 150 then for n, z in pairs(ZONES) do shot(n .. ".png", z) end end
  if t == 155 then for _, h in pairs(storage.hot) do if h.valid then h.temperature = 900 end end end
  if t == 160 then for n, z in pairs(ZONES) do shot(n .. "-notte.png", z, nil, nil, 0.5) end end
  if t == 171 then for n, z in pairs(ZONES) do shot(n .. "-b.png", z) end end
  if t == 176 then for n, z in pairs(ZONES) do shot(n .. "-c.png", z) end end
  if t == 172 then
    local count, list = {}, {}                        -- entities.json serve a tools/sheets/motion_check.py
    for _, m in pairs(storage.all) do
      if m.valid and m.status then
        local st = tostring(m.status)
        for k, v in pairs(defines.entity_status) do if v == m.status then st = k end end
        local key = m.name .. " " .. st
        count[key] = (count[key] or 0) + 1
        list[#list + 1] = {name = m.name, status = st, x = m.position.x, y = m.position.y, box = m.selection_box}
      end
    end
    local zones = {}
    for n, z in pairs(ZONES) do zones[n] = {x = z.x, y = z.y, w = z.w, h = z.h} end
    helpers.write_file("metal-check/entities.json", helpers.table_to_json({zones = zones, entities = list}))
    local out = {}
    for k, v in pairs(count) do out[#out + 1] = k .. " x" .. v end
    table.sort(out)
    helpers.write_file("metal-check/report.txt", table.concat(out, "\n") .. "\n", true)
    if storage.train and storage.train.valid then
      local tr = {"treno: stato " .. storage.train.state}
      for _, c in pairs(storage.train.carriages) do tr[#tr + 1] = c.name .. " " .. c.orientation end
      helpers.write_file("metal-check/report.txt", table.concat(tr, ", ") .. "\n", true)
    end
    -- il lancio: un pezzo alla volta, 60 fotogrammi
    if storage.silo and storage.silo.valid then
      storage.silo.rocket_parts = storage.silo.prototype.rocket_parts_required
      game.speed = 4
    end
  end
  if t > 200 and t % 60 == 0 and t <= 2600 and storage.silo.valid then
    local p = storage.silo.position
    if t == 1500 then storage.launched = storage.silo.launch_rocket() end
    game.take_screenshot({surface = S(), position = {p.x, p.y - 3}, resolution = {480, 560}, zoom = 1, daytime = 0, path = string.format("metal-check/silo-%04d.png", t), show_entity_info = false, force_render = true})
  end
  if t == 2640 then
    helpers.write_file("metal-check/report.txt", "lancio: " .. tostring(storage.launched) .. "\n", true)
    helpers.write_file("metal-check/done.txt", "ok")
  end
end)
