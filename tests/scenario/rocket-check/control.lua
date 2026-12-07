-- Razzo: salita dal pozzo, accensione e partenza, di giorno (giro 1) e di notte (giro 2), una foto ogni 6 tick.
-- Alla fine la capsula posata a terra, smontata e il relitto. Stati in report.txt.
local OUT = "rocket-check/"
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
  local tiles = {}
  for x = -60, 60 do for y = -60, 60 do tiles[#tiles + 1] = {name = "concrete", position = {x, y}} end end
  s.set_tiles(tiles)
  s.always_day = true
  game.forces.player.research_all_technologies()
  put("electric-energy-interface", -12, 8).electric_buffer_size = 1e10
  put("substation", -8, 6)
  storage.silo = put("rocket-silo", 0.5, 0.5)
  storage.silo.get_module_inventory().insert({name = "speed-module-3", count = 4})
  storage.run, storage.n = 1, 0
end)

local function shot(name, pos, res, zoom, night)
  game.take_screenshot({surface = S(), position = pos, resolution = res, zoom = zoom, show_entity_info = false,
    path = OUT .. name .. ".png", daytime = night and 0.5 or 0, force_render = true})
end

local names = {}
for k, v in pairs(defines.rocket_silo_status) do names[v] = k end

script.on_event(defines.events.on_tick, function(ev)
  local st, silo = storage, storage.silo
  if st.last then
    local t = ev.tick - st.last
    if t == 1 then st.box = put("cargo-pod-container", 20.5, 10.5); st.box.insert("iron-plate") end   -- vuota si smonta da sola
    if t == 20 then shot("terra", {20, 10}, {640, 512}, 2); shot("terra_notte", {20, 10}, {640, 512}, 2, true) end
    if t == 25 then st.box.die() end
    if t > 25 and t <= 85 and t % 5 == 0 then shot(string.format("cade_%02d", t), {20, 10}, {640, 512}, 2) end
    if t == 200 then shot("relitto", {20, 10}, {640, 512}, 2) end
    if t == 260 then helpers.write_file(OUT .. "done.txt", "ok") end
    return
  end
  local D, now = defines.rocket_silo_status, silo.rocket_silo_status
  if now ~= st.status then st.status = now; log_line(string.format("%d tick %d %s (foto %d)", st.run, ev.tick, names[now], st.n)) end
  if now == D.building_rocket and silo.rocket_parts < silo.prototype.rocket_parts_required then
    if st.launched then                                              -- giro finito: il razzo e partito
      st.launched, st.n, st.run = nil, 0, st.run + 1
      if st.run > 2 then st.last = ev.tick return end
    end
    silo.rocket_parts = silo.prototype.rocket_parts_required
  elseif now == D.rocket_ready and not st.launched then
    local inv = silo.get_inventory(defines.inventory.rocket_silo_rocket)
    if inv.is_empty() then inv.insert("satellite") end
    st.wait = (st.wait or 0) + 1
    if st.wait == 20 then shot("pronto" .. st.run, {0.5, -0.5}, {960, 1024}, 2, st.run == 2) end
    if st.wait > 40 and silo.launch_rocket() then st.launched, st.wait = ev.tick, nil end
  end
  local busy = now ~= D.building_rocket and now ~= D.create_rocket and now ~= D.rocket_ready
  if busy and ev.tick % 6 == 0 then
    st.n = st.n + 1
    shot(string.format("r%d_%03d", st.run, st.n), {2.5, -5}, {832, 1088}, 1, st.run == 2)
  end
end)
