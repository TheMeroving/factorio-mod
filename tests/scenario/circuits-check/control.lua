-- Connettori dei circuiti: ogni struttura in tutti i versi, collegata con filo rosso e verde a un combinatore.
-- Caselle dispari con condizione vera (luce verde), pari falsa (rossa). Una riga per struttura, uno scatto per riga
-- in script-output/circuits-check/.
local D = defines.direction
local DIRS = {D.north, D.east, D.south, D.west}
local W = defines.wire_connector_id
local OUT = "circuits-check/"
-- nome, lato della casella di prova, numero di versi
local LIST = {
  {"wooden-chest", 4, 1}, {"iron-chest", 4, 1}, {"steel-chest", 4, 1}, {"infinity-chest", 4, 1}, {"passive-provider-chest", 4, 1},
  {"active-provider-chest", 4, 1}, {"storage-chest", 4, 1}, {"buffer-chest", 4, 1}, {"requester-chest", 4, 1}, {"warehouse", 6, 1},
  {"small-lamp", 4, 1}, {"programmable-speaker", 4, 1}, {"display-panel", 4, 4},
  {"stone-furnace", 5, 1}, {"steel-furnace", 5, 1}, {"electric-furnace", 6, 1}, {"accumulator", 5, 1}, {"lab", 6, 1}, {"radar", 6, 1},
  {"centrifuge", 6, 1}, {"nuclear-reactor", 8, 1}, {"roboport", 7, 1}, {"cargo-landing-pad", 12, 1}, {"rocket-silo", 13, 1},
  {"assembling-machine-1", 6, 1}, {"assembling-machine-2", 6, 4}, {"assembling-machine-3", 6, 4},
  {"boiler", 6, 4}, {"heat-exchanger", 6, 4}, {"offshore-pump", 5, 4}, {"pump", 5, 4}, {"storage-tank", 6, 4}, {"pipe-to-ground", 4, 4},
  {"oil-refinery", 9, 4}, {"chemical-plant", 6, 4}, {"electric-mining-drill", 6, 4}, {"burner-mining-drill", 5, 4}, {"pumpjack", 6, 4},
  {"inserter", 4, 4}, {"fast-inserter", 4, 4}, {"long-handed-inserter", 4, 4}, {"burner-inserter", 4, 4}, {"bulk-inserter", 4, 4},
  {"splitter", 5, 4}, {"fast-splitter", 5, 4}, {"express-splitter", 5, 4}, {"train-stop", 6, 4},
}
local function S() return game.surfaces[1] end

local function put(name, x, y, dir, extra)
  local def = {name = name, position = {x, y}, direction = dir, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do def[k] = v end
  return S().create_entity(def) or error("non creato: " .. name)
end

local function link(e, x, y, on)
  local c = put("constant-combinator", x, y, D.north)
  for _, w in pairs({W.circuit_red, W.circuit_green}) do
    c.get_wire_connector(w, true).connect_to(e.get_wire_connector(w, true))
  end
  local b = e.get_or_create_control_behavior()
  if not b then return "senza comportamento" end
  for _, f in pairs({"read_contents", "circuit_read_hand_contents", "read_fluid", "circuit_read_resources", "read_temperature"}) do
    pcall(function() b[f] = true end)                                               -- accende la luce di lettura
  end
  local ok = pcall(function()
    b.circuit_enable_disable = true
    b.circuit_condition = {comparator = on and "=" or ">", first_signal = {type = "virtual", name = "signal-A"}, constant = 0}
  end)
  return ok and "" or "senza condizione"
end

local function row(name, size, n, build)
  local y = storage.y
  storage.rows[#storage.rows + 1] = {name = name, y = y, w = size * n, h = size}
  for k = 1, n do
    local ok, err = pcall(build, k, (k - 1) * size + size / 2, y + size / 2)
    if not ok then storage.log[#storage.log + 1] = name .. " " .. k .. ": " .. err
    elseif err and err ~= "" then storage.log[#storage.log + 1] = name .. " " .. k .. ": " .. err end
  end
  storage.y = y + size + 1
end

local function shot(r, tag, daytime)
  game.take_screenshot({surface = S(), position = {r.w / 2, r.y + r.h / 2}, resolution = {r.w * 64, r.h * 64}, zoom = 2, daytime = daytime or 0,
    path = OUT .. r.name .. (tag or "") .. ".png", show_entity_info = false, force_render = true})
end

script.on_event(defines.events.on_player_created, function()
  storage.rows, storage.log, storage.y = {}, {}, 0
  local s = S()
  s.request_to_generate_chunks({30, 200}, 9); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities_filtered({area = {{-30, -30}, {100, 460}}})) do if e.type ~= "character" then e.destroy() end end
  s.destroy_decoratives({})
  local tiles = {}
  for x = -10, 80 do for y = -10, 440 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  game.forces.player.research_all_technologies()

  for _, l in pairs(LIST) do
    local name, size, n = l[1], l[2], l[3]
    if prototypes.entity[name] then
      row(name, size, n, function(k, cx, cy)
        local d, p = DIRS[k], prototypes.entity[name]
        local w, h = p.tile_width, p.tile_height
        if k % 2 == 0 then w, h = h, w end
        local x, y = math.floor(cx) + (w % 2) / 2, math.floor(cy) + (h % 2) / 2
        if name == "offshore-pump" then                                             -- acqua davanti alla bocca
          local v, t = ({{0, -1}, {1, 0}, {0, 1}, {-1, 0}})[k], {}
          for i = -1, 1 do for j = 1, 2 do
            t[#t + 1] = {name = "water", position = {math.floor(x) - v[1] * -j + v[2] * i, math.floor(y) + v[2] * j + v[1] * i}}
          end end
          s.set_tiles(t)
        elseif p.type == "mining-drill" then
          local ore = name == "pumpjack" and "crude-oil" or "iron-ore"
          if name == "pumpjack" then s.create_entity({name = ore, position = {x, y}, amount = 1e6})
          else for i = -1, 1 do for j = -1, 1 do s.create_entity({name = ore, position = {x + i, y + j}, amount = 1e5}) end end end
        elseif name == "train-stop" then
          local r = ({{-2, 0}, {0, -2}, {2, 0}, {0, 2}})[k]
          x, y = 2 * math.floor(x / 2) + 1, 2 * math.floor(y / 2) + 1
          for i = -1, 1 do put("straight-rail", x + r[1] + (k % 2 == 0 and 2 * i or 0), y + r[2] + (k % 2 == 1 and 2 * i or 0), k % 2 == 0 and D.east or D.north) end
        end
        local e = put(name, x, y, d)
        return link(e, cx + size / 2 - 0.5, cy + size / 2 - 0.5, k % 2 == 1)
      end)
    end
  end

  for _, name in pairs({"pipe", "heat-pipe"}) do                                    -- tutte le 16 giunzioni
    row(name, 4, 16, function(k, cx, cy)
      local x, y, m = math.floor(cx) + 0.5, math.floor(cy) + 0.5, k - 1
      local e = put(name, x, y)
      for b, v in pairs({{0, -1}, {1, 0}, {0, 1}, {-1, 0}}) do
        if math.floor(m / 2 ^ (b - 1)) % 2 == 1 then put(name, x + v[1], y + v[2]) end
      end
      return link(e, x + 1, y + 1, k % 2 == 1)
    end)
  end

  for _, tier in pairs({"", "fast-", "express-"}) do
    local belt = tier .. "transport-belt"
    row(belt, 4, 4, function(k, cx, cy)                                             -- dritti
      local x, y, v = math.floor(cx) + 0.5, math.floor(cy) + 0.5, ({{0, -1}, {1, 0}, {0, 1}, {-1, 0}})[k]
      for i = -1, 1 do put(belt, x + i * v[1], y + i * v[2], DIRS[k]) end
      local e = s.find_entity(belt, {x, y})
      local l = e.get_transport_line(1); l.insert_at_back({name = "iron-plate"})
      return link(e, x + 1, y + 1, k % 2 == 1)
    end)
    row(belt .. "-curve", 4, 8, function(k, cx, cy)                                 -- curve nei due versi
      local x, y, q = math.floor(cx) + 0.5, math.floor(cy) + 0.5, (k - 1) % 4 + 1
      local V = {{0, -1}, {1, 0}, {0, 1}, {-1, 0}}
      local i = k <= 4 and q % 4 + 1 or (q + 2) % 4 + 1                             -- verso d'arrivo, a destra o a sinistra
      put(belt, x - V[i][1], y - V[i][2], DIRS[i]); put(belt, x + V[q][1], y + V[q][2], DIRS[q])
      local e = put(belt, x, y, DIRS[q])
      local a = {x + 1, y + 1}
      return link(e, a[1], a[2], k % 2 == 1)
    end)
    row(belt .. "-incrocio", 4, 4, function(k, cx, cy)                              -- nastro con immissioni laterali
      local x, y, V = math.floor(cx) + 0.5, math.floor(cy) + 0.5, {{0, -1}, {1, 0}, {0, 1}, {-1, 0}}
      for i = -1, 1 do put(belt, x + i * V[k][1], y + i * V[k][2], DIRS[k]) end
      for _, j in pairs({k % 4 + 1, (k + 2) % 4 + 1}) do put(belt, x - V[j][1], y - V[j][2], DIRS[j]) end
      return link(s.find_entity(belt, {x, y}), x + 1, y + 1, k % 2 == 1)
    end)
  end
  helpers.write_file(OUT .. "report.txt", table.concat(storage.log, "\n") .. "\nrighe " .. #storage.rows .. "\n")
  helpers.write_file(OUT .. "rows.json", helpers.table_to_json(storage.rows))
  storage.t0 = game.tick
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  if t >= 60 and t < 60 + #storage.rows then shot(storage.rows[t - 59]) end
  if t >= 200 and t < 200 + #storage.rows then shot(storage.rows[t - 199], "-notte", 0.5) end
  if t == 300 then                                                                  -- il magazzino trasmette il contenuto
    local w = S().find_entities_filtered({name = "warehouse"})[1]
    if w then w.insert({name = "iron-plate", count = 123}) end
  elseif t == 310 then
    local w = S().find_entities_filtered({name = "warehouse"})[1]
    local n = w and w.get_signal({type = "item", name = "iron-plate"}, W.circuit_red)
    helpers.write_file(OUT .. "report.txt", "magazzino, lastre lette sul filo rosso: " .. tostring(n) .. "\n", true)
  end
  if t == 320 then helpers.write_file(OUT .. "done.txt", "ok") end
end)
