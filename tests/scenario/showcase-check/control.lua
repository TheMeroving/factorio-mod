-- La stessa mappa di showcase, accelerata, con il rapporto degli stati a tempi diversi e gli scatti di
-- ogni zona in script-output/showcase-check/. Serve a controllare che nella vetrina nulla si fermi.
local V = require("vetrina")
local OUT = "showcase-check/"
local TIMES = {[1800] = true, [7200] = true, [14400] = true, [25200] = true}
local function write(t) helpers.write_file(OUT .. "report.txt", t .. "\n", true) end

script.on_event(defines.events.on_player_created, function(e)
  V.start(game.get_player(e.player_index))
  storage.t0 = game.tick
  write("errori: " .. #V.errors); for _, x in pairs(V.errors) do write("  " .. x) end
  game.speed = 8
end)
script.on_nth_tick(120, V.keep)

script.on_event(defines.events.on_train_changed_state, function(e)
  local t = e.train
  if t.state == defines.train_state.wait_station then
    storage.visits = storage.visits or {}
    local k = "treno " .. t.id .. " " .. (t.station and t.station.backer_name .. " y=" .. t.station.position.y or "?"); storage.visits[k] = (storage.visits[k] or 0) + 1
  end
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.t0 then return end
  local t = e.tick - storage.t0
  local s = game.surfaces[1]
  if t >= 600 and t < 840 and t % 30 == 0 then       -- quale lampada della fila e accesa
    local on = ""
    for _, l in pairs(s.find_entities_filtered({name = "small-lamp", area = {{3, 63}, {19, 64}}})) do on = on .. (l.status == defines.entity_status.working and "X" or "-") end
    write("lampade " .. on)
  end
  if t == 900 then                                  -- pannello: un clic simulato porta al silo
    local p = game.players[1]
    V.on_click({player_index = 1, element = p.gui.left.vetrina["vetrina-7"]})
    write("dopo il clic: " .. p.position.x .. ", " .. p.position.y)
    game.take_screenshot({player = p, by_player = p, show_gui = true, resolution = {1920, 1080}, zoom = 1, path = OUT .. "pannello.png", force_render = true})
  end
  if TIMES[t] then
    local names, count = {}, {}
    for k, v in pairs(defines.entity_status) do names[v] = k end
    for _, m in pairs(s.find_entities_filtered({force = "player"})) do
      if m.status and not ({["transport-belt"] = 1, pipe = 1, ["heat-pipe"] = 1, container = 1})[m.type] then
        local k = m.name .. " " .. (names[m.status] or m.status); count[k] = count[k] or {0, ""}
        count[k][1] = count[k][1] + 1; count[k][2] = count[k][2] .. string.format(" (%.0f,%.0f)", m.position.x, m.position.y)
      end
    end
    local out = {}
    for k, v in pairs(count) do out[#out + 1] = k .. " x" .. v[1] .. ((k:find(" working") or v[1] > 6) and "" or v[2]) end
    table.sort(out)
    write("== tick " .. t .. " piattaforma " .. (storage.v.pad and storage.v.pad.get_inventory(defines.inventory.cargo_landing_pad_main).get_item_count() or "?") .. " lanci " .. storage.v.launches .. " silo " .. tostring(storage.v.silo and storage.v.silo.rocket_parts) .. "\n" .. table.concat(out, "\n"))
    for k, v in pairs(storage.visits or {}) do write(k .. ": " .. v) end
    for k, l in pairs(storage.v.locos or {}) do write(string.format("loco %d: %.0f, %.0f stato %d, carrozze %d", k, l.position.x, l.position.y, l.train.state, #l.train.carriages)) end
    for i, z in pairs(V.zones) do
      local b = z[4] or {z[2] - 36, z[3] - 18, z[2] + 36, z[3] + 18}
      game.take_screenshot({surface = s, position = {(b[1] + b[3]) / 2, (b[2] + b[4]) / 2}, resolution = {(b[3] - b[1] + 6) * 32, (b[4] - b[2] + 6) * 32}, zoom = 1, daytime = 0,
        path = OUT .. string.format("%02d-%05d.png", i, t), show_entity_info = false, force_render = true})
    end
    game.take_screenshot({surface = s, position = {64, 46}, resolution = {3000, 2400}, zoom = 0.5, daytime = 0, path = OUT .. "tutto-" .. t .. ".png", show_entity_info = false, force_render = true})
  end
  if t == 25260 then helpers.write_file(OUT .. "done.txt", "ok") end
end)
