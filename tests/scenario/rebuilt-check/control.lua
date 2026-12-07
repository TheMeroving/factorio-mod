-- Prova del lotto 5 (entita dei primi lotti rifatte in metallo): tutti i versi, in funzione, con tubi e
-- fili collegati. Scatti di giorno, di notte e a distanza di pochi tick in script-output/rebuilt-check/.
local D = defines.direction
local DIRS = {D.north, D.east, D.south, D.west}
local ZONES = {}
local function S() return game.surfaces[1] end

local function put(name, x, y, dir, extra)
  local def = {name = name, position = {x, y}, direction = dir, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do def[k] = v end
  local e = S().create_entity(def)
  if not e then error("non creato: " .. name .. " " .. x .. "," .. y) end
  storage.all[#storage.all + 1] = e
  return e
end

local function pipes(e, n, fluid, temp)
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

local function ore(name, x, y, r)
  for i = -r, r do for j = -r, r do S().create_entity({name = name, position = {x + i, y + j}, amount = 1e5}) end end
end

ZONES.trivelle = {x = 0, y = 0, w = 30, h = 24, build = function(x, y)
  put("electric-energy-interface", x + 28, y + 2).electric_buffer_size = 1e10
  for k = 0, 2 do put("substation", x + 4 + k * 10, y + 6) end
  local V = {{0, -2}, {2, 0}, {0, 2}, {-2, 0}}
  for k, d in pairs(DIRS) do
    local px, py = x + 3.5 + (k - 1) * 6, y + 3.5
    if k == 3 then py = y + 2.5 end
    ore(k == 4 and "uranium-ore" or "iron-ore", px, py, 2)
    local e = put("electric-mining-drill", px, py, d)
    put("transport-belt", px + V[k][1], py + V[k][2], D.east)
    if k == 4 then pipes(e, 1); e.insert_fluid({name = "sulfuric-acid", amount = 100}) end
    for m = 0, 1 do
      local bx, by = x + 3 + (k - 1) * 6, y + 12 + m * 6
      ore("iron-ore", bx, by, 1)
      local b = put("burner-mining-drill", bx, by, d, {mirror = m == 1}); b.insert({name = "coal", count = 5})
      put("wooden-chest", b.drop_position.x, b.drop_position.y)
    end
  end
end}

ZONES.vapore = {x = 40, y = 0, w = 34, h = 28, build = function(x, y)
  for k, d in pairs(DIRS) do
    local px, py = x + 4 + (k - 1) * 7, y + 4
    if k % 2 == 1 then px = px + 0.5 else py = py + 0.5 end
    local b = put("boiler", px, py, d); b.insert({name = "coal", count = 20}); pipes(b, 2); b.insert_fluid({name = "water", amount = 200})
  end
  local load = put("electric-energy-interface", x + 21, y + 15)
  load.power_production, load.power_usage, load.electric_buffer_size = 0, 1.5e6 / 60, 1e7
  put("substation", x + 18, y + 15); put("substation", x + 8, y + 18)
  for k, d in pairs({D.north, D.east}) do
    local t = put("steam-engine", x + 4.5 + (k - 1) * 9, y + 13.5, d); pipes(t, 1); t.insert_fluid({name = "steam", amount = 200, temperature = 165})
  end
  for k, d in pairs({D.north, D.east}) do
    local t = put("storage-tank", x + 4.5 + (k - 1) * 8, y + 22.5, d); pipes(t, 2)
    t.insert_fluid({name = k == 1 and "water" or "crude-oil", amount = k == 1 and 20000 or 11000})
  end
  local tiles = {}
  for i = 20, 33 do for j = 23, 27 do tiles[#tiles + 1] = {name = "water", position = {x + i, y + j}} end end
  S().set_tiles(tiles)
  put("big-electric-pole", x + 27, y + 16)
end}

ZONES.acqua = {x = 80, y = 0, w = 22, h = 22, build = function(x, y)
  local tiles = {}
  for i = 6, 15 do for j = 6, 15 do tiles[#tiles + 1] = {name = "water", position = {x + i, y + j}} end end
  S().set_tiles(tiles)
  put("offshore-pump", x + 10.5, y + 16.5, D.north); put("offshore-pump", x + 5.5, y + 10.5, D.east)
  put("offshore-pump", x + 10.5, y + 5.5, D.south); put("offshore-pump", x + 16.5, y + 10.5, D.west)
  for k = 1, 4 do
    put("pipe", x + 10.5, y + 16.5 + k); put("pipe", x + 5.5 - k, y + 10.5); put("pipe", x + 10.5, y + 5.5 - k); put("pipe", x + 16.5 + k, y + 10.5)
  end
  for _, p in pairs({{9.5, 19.5}, {2.5, 9.5}, {9.5, 2.5}, {19.5, 9.5}}) do                 -- scarichi: le pompe girano solo se l'acqua scorre
    put("infinity-pipe", x + p[1], y + p[2]).set_infinity_pipe_filter({name = "water", percentage = 0, mode = "exactly"})
  end
  for j, row in pairs({"####.#", "#..###", "####.#", ".#....", "####.#"}) do
    for i = 1, #row do if row:sub(i, i) == "#" then put("pipe", x + i - 0.5, y + 16.5 + j - 0.5 + 0.5) end end
  end
  put("pipe-to-ground", x + 14.5, y + 18.5, D.west); put("pipe-to-ground", x + 18.5, y + 18.5, D.east)
  put("pipe-to-ground", x + 20.5, y + 14.5, D.north); put("pipe-to-ground", x + 20.5, y + 19.5, D.south)
end}

ZONES.casse = {x = 0, y = 34, w = 30, h = 20, build = function(x, y)
  for k, n in pairs({"wooden-chest", "iron-chest", "steel-chest", "infinity-chest", "passive-provider-chest", "requester-chest"}) do
    put(n, x + 1.5 + k * 2, y + 2.5); put(n, x + 1.5 + k * 2, y + 3.5)
  end
  put("warehouse", x + 20.5, y + 3.5); put("assembling-machine-2", x + 24.5, y + 3.5)
  put("electric-energy-interface", x + 28, y + 12)
  put("substation", x + 25, y + 11); put("big-electric-pole", x + 20, y + 11); put("big-electric-pole", x + 12, y + 14)
  put("medium-electric-pole", x + 8.5, y + 9.5); put("medium-electric-pole", x + 3.5, y + 9.5)
  put("small-electric-pole", x + 3.5, y + 14.5); put("small-electric-pole", x + 7.5, y + 15.5)
  local a, b, c = put("small-electric-pole", x + 16.5, y + 8.5), put("medium-electric-pole", x + 22.5, y + 7.5), put("substation", x + 17, y + 17)
  local W = defines.wire_connector_id
  a.get_wire_connector(W.circuit_red, true).connect_to(b.get_wire_connector(W.circuit_red, true))
  S().find_entity("big-electric-pole", {x + 20, y + 11}).get_wire_connector(W.circuit_green, true).connect_to(c.get_wire_connector(W.circuit_green, true))
  for k = 0, 2 do
    local f = put("stone-furnace", x + 3 + k * 3, y + 18)
    if k > 0 then f.insert({name = "coal", count = 20}); f.insert({name = "iron-ore", count = 50}) end
  end
  put("steel-furnace", x + 12, y + 18).insert({name = "coal", count = 5})
end}

local function shot(path, z, daytime)
  game.take_screenshot({surface = S(), position = {z.x + z.w / 2, z.y + z.h / 2}, resolution = {z.w * 64, z.h * 64}, zoom = 2, daytime = daytime or 0,
    path = "rebuilt-check/" .. path, show_entity_info = false, force_render = true})
end

script.on_event(defines.events.on_player_created, function()
  storage.all = {}
  local s = S()
  s.request_to_generate_chunks({50, 30}, 6); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities_filtered({area = {{-20, -20}, {130, 80}}})) do if e.type ~= "character" then e.destroy() end end
  local tiles = {}
  for x = -10, 120 do for y = -10, 70 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  game.forces.player.research_all_technologies()
  local out = {}
  for n, z in pairs(ZONES) do local ok, err = pcall(z.build, z.x, z.y); out[#out + 1] = n .. ": " .. (ok and "ok" or err) end
  helpers.write_file("rebuilt-check/report.txt", table.concat(out, "\n") .. "\n", false)
  storage.t0 = game.tick
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t == 200 then for n, z in pairs(ZONES) do shot(n .. ".png", z) end end
  if t == 207 then for n, z in pairs(ZONES) do shot(n .. "-b.png", z) end end
  if t == 215 then for n, z in pairs(ZONES) do shot(n .. "-c.png", z) end end
  if t == 220 then for n, z in pairs(ZONES) do shot(n .. "-notte.png", z, 0.5) end end
  if t == 210 then
    local count, list, zones, out = {}, {}, {}, {}        -- entities.json per tools/sheets/motion_check.py
    for _, m in pairs(storage.all) do
      if m.valid and m.status then
        local st = tostring(m.status)
        for k, v in pairs(defines.entity_status) do if v == m.status then st = k end end
        count[m.name .. " " .. st] = (count[m.name .. " " .. st] or 0) + 1
        list[#list + 1] = {name = m.name, status = st, x = m.position.x, y = m.position.y, box = m.selection_box}
      end
    end
    for n, z in pairs(ZONES) do zones[n] = {x = z.x, y = z.y, w = z.w, h = z.h} end
    helpers.write_file("rebuilt-check/entities.json", helpers.table_to_json({zones = zones, entities = list}))
    for k, v in pairs(count) do out[#out + 1] = k .. " x" .. v end
    table.sort(out); helpers.write_file("rebuilt-check/report.txt", table.concat(out, "\n") .. "\n", true)
  end
  if t == 240 then helpers.write_file("rebuilt-check/done.txt", "ok") end
end)
