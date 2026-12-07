-- Costo di scripts/wires.lua quando si posano pali, al crescere della rete, e prova sotto stress.
-- Va lanciato SENZA il mod: le funzioni sono chiamate da qui, cosi' si misurano solo loro.
--  1. Per ogni rete: 10 pali posati uno ogni 5 tick (come farebbero i robot), tempo di ogni tick.
--  2. Stress: pali posati e tolti a caso mentre il ricalcolo e' in corso; alla fine, a lavoro
--     esaurito, si contano le violazioni delle regole 3 e 4 (docs/rete-elettrica.md).
-- Rapporto in script-output/wire-bench.txt (i tempi si leggono da fuori: un profiler non si
-- puo' confrontare in Lua).
local M = require("wires")
local SIZES = {100, 300, 1000, 3000}
local TRIES = 10
local STRESS = 600            -- tick di posa e rimozione

local function write(t) helpers.write_file("wire-bench.txt", t, true) end

local function pole(s, x, y)
  return s.create_entity({name = "medium-electric-pole", position = {x, y}, force = "player"})
end

local function surface(name, size)
  local s = game.create_surface(name, {width = 1000, height = 1000, default_enable_all_autoplace_controls = false})
  s.request_to_generate_chunks({size / 2, size / 2}, math.ceil(size / 64) + 1); s.force_generate_chunk_requests()
  for _, e in pairs(s.find_entities()) do e.destroy() end
  local t = {}
  for x = -10, size + 10 do for y = -10, size + 10 do t[#t + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(t)
  return s
end

-- Pali che non hanno fili visibili pur essendo collegati, e pali che dai fili visibili non
-- arrivano a una fonte pur avendone una in rete. Calcolo indipendente da wires.lua.
local function violations(s)
  local all = s.find_entities_filtered({type = "electric-pole"})
  local vis, reached, queue, net, bare = {}, {}, {}, {}, 0
  for _, p in pairs(all) do
    local u, any = p.unit_number, 0
    vis[u] = {}
    for _, c in pairs(p.get_wire_connector(defines.wire_connector_id.pole_copper, true).connections) do
      any = any + 1
      if c.origin ~= defines.wire_origin.script then table.insert(vis[u], c.target.owner.unit_number) end
    end
    if any > 0 and #vis[u] == 0 then bare = bare + 1 end
    local d, q = p.prototype.get_supply_area_distance(), p.position
    if s.count_entities_filtered({area = {{q.x - d, q.y - d}, {q.x + d, q.y + d}}, type = "solar-panel", limit = 1}) > 0 then
      reached[u] = true; queue[#queue + 1] = u; net[p.electric_network_id] = true
    end
  end
  local h = 1
  while queue[h] do
    for _, v in pairs(vis[queue[h]]) do if not reached[v] then reached[v] = true; queue[#queue + 1] = v end end
    h = h + 1
  end
  local far = 0
  for _, p in pairs(all) do if net[p.electric_network_id] and not reached[p.unit_number] then far = far + 1 end end
  return #all, bare, far
end

local function build(n)
  local side = math.ceil(math.sqrt(n))
  local s = surface("rete-" .. n, side * 7)
  local first
  for i = 0, n - 1 do
    local p = pole(s, (i % side) * 7 + 0.5, math.floor(i / side) * 7 + 0.5)
    M.on_pole_built(p); first = first or p
    if i % 25 == 0 then s.create_entity({name = "solar-panel", position = {p.position.x + 3, p.position.y + 3}, force = "player"}) end
  end
  M.fix_network(first)
  storage.run = {n = n, s = s, side = side, k = 0, t = 0}
end

local function bench_tick()
  local r = storage.run
  local place = helpers.create_profiler(true)
  if r.t % 5 == 0 and r.k < TRIES then
    r.k = r.k + 1
    local i = math.floor(r.n / 2) + r.k
    local p = pole(r.s, (i % r.side) * 7 + 2.5, math.floor(i / r.side) * 7 + 0.5)
    place.reset(); M.pole_placed(p); place.stop()
    write({"", "posa ", r.n, " ", place, "\n"})
  end
  r.t = r.t + 1
  local step = helpers.create_profiler(true)
  step.reset(); M.process_pending(); step.stop()
  write({"", "tick ", r.n, " ", step, "\n"})
  if r.k == TRIES and not M.busy() then
    local all, bare, far = violations(r.s)
    write(string.format("fine %d: %d tick, %d pali, senza filo %d, lontani dalla fonte %d\n", r.n, r.t, all, bare, far))
    storage.run = nil
  end
end

local function stress_tick()
  local x = storage.stress
  x.t = x.t + 1
  if x.t <= STRESS then
    for _ = 1, 3 do
      local q = {x.rnd(0, 250) + 0.5, x.rnd(0, 250) + 0.5}
      if x.s.can_place_entity({name = "medium-electric-pole", position = q, force = "player"}) then
        local p = pole(x.s, q[1], q[2]); M.pole_placed(p); x.list[#x.list + 1] = p
      end
    end
    if x.t > 200 then
      local i = x.rnd(1, #x.list)
      local p = table.remove(x.list, i)
      if p.valid then M.on_pole_removed(p); p.destroy() end
    end
    if storage.wires_job then x.during = x.during + 1 end
    -- salvataggio a meta' lavoro: ricaricato, deve finire con lo stesso risultato
    if x.t >= STRESS - 20 and storage.wires_job and not x.saved then
      x.saved = true
      write("salvato al tick " .. x.t .. " in fase " .. storage.wires_job.phase .. "\n")
      game.auto_save("wire-bench")
    end
  end
  M.process_pending()
  if x.t > STRESS and not M.busy() then
    local all, bare, far = violations(x.s)
    write(string.format("stress: %d pali, %d tick con un lavoro aperto, finito al tick %d, senza filo %d, lontani dalla fonte %d\n",
      all, x.during, x.t, bare, far))
    storage.stress, storage.finished = nil, true
    helpers.write_file("wire-bench-done.txt", "ok")
  end
end

script.on_event(defines.events.on_tick, function(e)
  if storage.finished or e.tick < 60 then return end
  if storage.run then return bench_tick() end
  if storage.stress then return stress_tick() end
  storage.next = (storage.next or 0) + 1
  if SIZES[storage.next] then return build(SIZES[storage.next]) end
  local s = surface("stress", 250)
  for _, q in pairs({{20, 20}, {230, 125}, {120, 240}}) do s.create_entity({name = "solar-panel", position = q, force = "player"}) end
  storage.stress = {s = s, t = 0, list = {}, during = 0, rnd = game.create_random_generator(77)}
end)
