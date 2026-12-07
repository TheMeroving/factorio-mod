-- Atterraggio sulla piazzola: lancia un razzo con satellite e fotografa la capsula ogni 4 tick, dall'arrivo
-- alla chiusura del portello, prima di giorno e poi di notte. Posizioni in report.txt.
local OUT = "pad-check/"
local function S() return game.surfaces[1] end
local function log_line(t) helpers.write_file(OUT .. "report.txt", t .. "\n", true) end

local function put(name, x, y, extra)
  local def = {name = name, position = {x, y}, force = "player", create_build_effect_smoke = false}
  for k, v in pairs(extra or {}) do def[k] = v end
  return assert(S().create_entity(def), name)
end

script.on_init(function()
  local s = S()
  s.request_to_generate_chunks({0, 0}, 3); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities({{-60, -60}, {60, 60}})) do if e.type ~= "character" then e.destroy() end end
  local tiles = {}
  for x = -50, 50 do for y = -50, 50 do tiles[#tiles + 1] = {name = "concrete", position = {x, y}} end end
  s.set_tiles(tiles)
  s.always_day = true
  game.forces.player.research_all_technologies()
  put("electric-energy-interface", -12, 8).electric_buffer_size = 1e10
  put("substation", -12, 4)
  storage.silo = put("rocket-silo", -20.5, 0.5)
  storage.silo.get_module_inventory().insert({name = "speed-module-3", count = 4})
  storage.pad = put("cargo-landing-pad", 0, 0)
  storage.run, storage.n, storage.quiet = 1, 0, 0
end)

local function shot(name)
  game.take_screenshot({surface = S(), position = {0.75, -2.5}, resolution = {640, 704}, zoom = 2, show_entity_info = false,
    path = OUT .. name .. ".png", daytime = storage.run == 2 and 0.5 or 0, force_render = true})
end

script.on_event(defines.events.on_tick, function(ev)
  local st = storage
  if st.done then if ev.tick > st.done + 60 then helpers.write_file(OUT .. "done.txt", "ok"); st.done = math.huge end return end
  if ev.tick == 30 then shot("chiuso") end
  local silo = st.silo
  if not st.launched then
    if silo.rocket_silo_status == defines.rocket_silo_status.building_rocket and silo.rocket_parts < silo.prototype.rocket_parts_required then
      silo.rocket_parts = silo.prototype.rocket_parts_required
    elseif silo.rocket_silo_status == defines.rocket_silo_status.rocket_ready then
      local inv = silo.get_inventory(defines.inventory.rocket_silo_rocket)
      if inv.is_empty() then inv.insert("satellite") end
      if silo.launch_rocket() then st.launched = ev.tick; log_line("lancio " .. st.run .. " tick " .. ev.tick) end
    end
    return
  end
  if ev.tick % 4 ~= 0 then return end
  local pods = S().find_entities_filtered({type = "cargo-pod", area = {{-8, -16}, {9, 8}}})
  if #pods > 0 then st.seen, st.quiet = true, 0 elseif st.seen then st.quiet = st.quiet + 1 end
  if not st.seen then
    if ev.tick > st.launched + 6000 then log_line("nessuna capsula"); st.done = ev.tick end
    return
  end
  st.n = st.n + 1
  local p = pods[1]
  log_line(string.format("%d %03d %s", st.run, st.n, p and string.format("%.3f %.3f %s", p.position.x, p.position.y, p.cargo_pod_state) or "-"))
  shot(string.format("v%d_%03d", st.run, st.n))
  if st.quiet > 40 then
    log_line("in piazzola: " .. st.pad.get_inventory(defines.inventory.cargo_landing_pad_main).get_item_count())
    st.seen, st.launched, st.n, st.quiet, st.run = nil, nil, 0, 0, st.run + 1
    if st.run > 2 then st.done = ev.tick end
  end
end)
