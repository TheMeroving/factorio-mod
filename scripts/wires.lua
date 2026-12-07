-- Fili dei pali: pochi fili visibili, collegamenti logici identici al vanilla
-- (docs/rete-elettrica.md, richieste del 2026-12-03).
--
-- Regole (la 4 e del 2026-12-04):
--  1. Il gioco collega i pali come nel vanilla (fino a 5 fili).
--  2. Quando si costruisce un palo, dei suoi fili nuovi resta visibile solo quello verso il
--     palo collegato piu vicino; gli altri vengono staccati e ricollegati con origine
--     "script", che il gioco non disegna mai.
--  3. Invariante: ogni palo che ha almeno un collegamento ha almeno un filo visibile. Se
--     non ne ha, si rende visibile il collegamento verso il palo collegato piu vicino.
--     Si controlla dopo ogni costruzione (palo nuovo e suoi vicini) e dopo ogni
--     demolizione (vicini del palo tolto, al tick successivo, quando il gioco li ha gia
--     ricollegati fra loro).
--  4. Seguendo i fili visibili si arriva a una fonte di energia: vedi "Ricalcolo a passi".
--
-- Errori corretti: la prima versione controllava solo il palo nuovo, quindi un palo
-- isolato che riceveva solo un filo invisibile restava collegato senza fili visibili, e
-- dopo una demolizione i vicini potevano restare con soli fili invisibili (segnalato
-- dall'utente). Prima ancora: auto_connect_up_to_n_wires = 1 nel prototipo, scartato.

local M = {}

local COPPER = defines.wire_connector_id.pole_copper
local PLAYER = defines.wire_origin.player
local SCRIPT = defines.wire_origin.script

local function dist2(a, b)
  return (a.position.x - b.position.x) ^ 2 + (a.position.y - b.position.y) ^ 2
end

local function connections(pole)
  local own = pole.get_wire_connector(COPPER, false)
  return own, own and own.connections or {}
end

-- Rende invisibile un collegamento visibile (o viceversa) senza staccare la rete.
local function set_origin(own, target, from, to)
  own.disconnect_from(target, from)
  own.connect_to(target, false, to)
end

-- Regola 3: almeno un filo visibile se il palo e collegato.
function M.ensure_visible(pole)
  if not (pole and pole.valid and pole.type == "electric-pole") then return end
  local own, conns = connections(pole)
  if not own or #conns == 0 then return end
  local nearest
  for _, c in pairs(conns) do
    if c.origin == PLAYER then return end
    if not nearest or dist2(pole, c.target.owner) < dist2(pole, nearest.owner) then
      nearest = c.target
    end
  end
  if nearest then set_origin(own, nearest, SCRIPT, PLAYER) end
end

local function neighbours(pole)
  local list = {}
  local _, conns = connections(pole)
  for _, c in pairs(conns) do list[#list + 1] = c.target.owner end
  return list
end

-- Regola 2 e 3 alla costruzione.
function M.on_pole_built(pole)
  if not (pole and pole.valid and pole.type == "electric-pole") then return end
  local own, conns = connections(pole)
  if not own then return end
  local visible = {}
  for _, c in pairs(conns) do
    if c.origin == PLAYER then visible[#visible + 1] = c.target end
  end
  table.sort(visible, function(a, b) return dist2(pole, a.owner) < dist2(pole, b.owner) end)
  for i = 2, #visible do set_origin(own, visible[i], PLAYER, SCRIPT) end
  M.ensure_visible(pole)
  for _, other in pairs(neighbours(pole)) do M.ensure_visible(other) end
end

-- Regola 3 alla demolizione: si annotano i vicini, li si controlla al tick dopo.
function M.on_pole_removed(pole)
  if not (pole and pole.valid and pole.type == "electric-pole") then return end
  storage.wires_pending = storage.wires_pending or {}
  for _, other in pairs(neighbours(pole)) do
    storage.wires_pending[#storage.wires_pending + 1] = other
  end
end

---------------------------------------------------------------------------
-- Regola 4: seguendo i fili visibili, da ogni palo si arriva a una fonte di energia
-- (se la rete ne ha una). Fonte = entita che produce o cede energia alla rete nell'area
-- di alimentazione del palo. Se un gruppo di pali uniti da fili visibili non contiene
-- fonti, si rende visibile il collegamento invisibile che porta piu vicino a una fonte
-- (in numero di collegamenti), e si ripete finche ogni gruppo e attaccato a una fonte.
---------------------------------------------------------------------------
local SOURCE_TYPES = {"generator", "burner-generator", "solar-panel", "accumulator",
                      "electric-energy-interface", "fusion-generator", "lightning-attractor"}
local MAX_SUPPLY = 32         -- raggio massimo di ricerca dei pali attorno a una fonte

local supply = {}             -- distanza per nome e qualita: dipende solo dai prototipi

local function supply_box(pole)
  local key = pole.name .. "/" .. pole.quality.name
  local d = supply[key]
  if not d then
    d = pole.prototype.get_supply_area_distance(pole.quality)
    supply[key] = d
  end
  local p = pole.position
  return {{p.x - d, p.y - d}, {p.x + d, p.y + d}}
end

local function is_source_pole(pole)
  return pole.surface.count_entities_filtered({area = supply_box(pole), type = SOURCE_TYPES,
                                               limit = 1}) > 0
end

---------------------------------------------------------------------------
-- Ricalcolo a passi (2026-12-08). Prima si ripercorreva tutta la rete a ogni palo posato, in
-- un solo tick: 37 ms con 1000 pali. Ora chi cambia la rete segna il palo in
-- storage.wires_dirty e on_tick porta avanti un lavoro alla volta, con un tetto per tick;
-- piu pali segnati nella stessa rete si risolvono con un solo lavoro. Lo stato sta tutto in
-- storage, cosi un salvataggio a meta lavoro riprende da dove era.
--
-- Fasi di un lavoro:
--  collect  pali della rete, vicini e fonti (l'unica che interroga il gioco, la piu cara)
--  reach    pali raggiunti dalle fonti seguendo i fili visibili; se sono tutti, fine
--  hops     distanza dalla fonte in numero di collegamenti, su tutti i fili
--  heap     collegamenti invisibili fra un palo raggiunto e uno no
--  link     si rende visibile il migliore (meno passi dalla fonte, poi il piu corto), si
--           segna raggiunto tutto il gruppo che c'e dietro, e si ripete
---------------------------------------------------------------------------
local BUDGET = 160            -- unita di lavoro per tick
local COLLECT_COST = 8        -- un palo in "collect"; nelle altre fasi un palo costa 1

local function mark(pole)
  storage.wires_dirty = storage.wires_dirty or {}
  storage.wires_dirty[pole.unit_number] = {pole = pole, job = storage.wires_job_id or 0}
end

local function new_job(start)
  local u = start.unit_number
  return {phase = "collect", poles = {[u] = start}, order = {u}, head = 1, adj = {}, pos = {},
          sources = {}, reached = {}, count = 0, hops = {}, heap = {}}
end

-- Mucchio binario: il collegamento migliore in cima. A parita decidono i numeri dei pali,
-- cosi il risultato non dipende dall'ordine di visita.
local function before(a, b)
  if a.h ~= b.h then return a.h < b.h end
  if a.d ~= b.d then return a.d < b.d end
  if a.from ~= b.from then return a.from < b.from end
  return a.to < b.to
end

local function push(heap, x)
  local i = #heap + 1
  while i > 1 do
    local up = math.floor(i / 2)
    if not before(x, heap[up]) then break end
    heap[i] = heap[up]; i = up
  end
  heap[i] = x
end

local function pop(heap)
  local top, last, n = heap[1], heap[#heap], #heap - 1
  heap[n + 1] = nil
  if n > 0 then
    local i = 1
    while 2 * i <= n do
      local k = 2 * i
      if k < n and before(heap[k + 1], heap[k]) then k = k + 1 end
      if not before(heap[k], last) then break end
      heap[i] = heap[k]; i = k
    end
    heap[i] = last
  end
  return top
end

-- Collegamenti invisibili dal palo raggiunto u verso pali non ancora raggiunti.
local function push_links(job, u)
  local p = job.pos[u]
  for v, origin in pairs(job.adj[u]) do
    if origin == SCRIPT and job.adj[v] and not job.reached[v] then
      local q = job.pos[v]
      push(job.heap, {h = job.hops[u], d = (p.x - q.x) ^ 2 + (p.y - q.y) ^ 2, from = u, to = v})
    end
  end
end

local function reach(job, u)
  if job.reached[u] then return end
  job.reached[u] = true
  job.count = job.count + 1
  job.queue[#job.queue + 1] = u
end

-- La rete puo essere cambiata dopo "collect": si tocca il filo solo se c'e ancora.
local function show_link(job, link)
  local a, b = job.poles[link.from], job.poles[link.to]
  if not (a.valid and b.valid) then return end
  local own, conns = connections(a)
  for _, c in pairs(conns) do
    if c.origin == SCRIPT and c.target.owner == b then
      set_origin(own, c.target, SCRIPT, PLAYER)
      return
    end
  end
end

local function start_queue(job, phase)
  job.phase, job.queue, job.head = phase, {}, 1
end

local PHASES = {}

function PHASES.collect(job)
  local u = job.order[job.head]
  if not u then
    if #job.sources == 0 then job.phase = "done" return 1 end   -- rete senza fonti
    start_queue(job, "reach")
    for _, s in pairs(job.sources) do reach(job, s) end
    return #job.sources
  end
  job.head = job.head + 1
  local pole = job.poles[u]
  if not pole.valid then return 1 end
  -- un palo segnato prima di questo lavoro e risolto da questo lavoro
  local dirty = storage.wires_dirty
  if dirty and dirty[u] and job.id and dirty[u].job < job.id then dirty[u] = nil end
  local adj = {}
  local _, conns = connections(pole)
  for _, c in pairs(conns) do
    local other = c.target.owner
    local v = other.unit_number
    if not job.poles[v] and other.type == "electric-pole" then   -- non gli interruttori
      job.poles[v] = other
      job.order[#job.order + 1] = v
    end
    if job.poles[v] and adj[v] ~= PLAYER then adj[v] = c.origin end
  end
  job.adj[u], job.pos[u] = adj, pole.position
  if is_source_pole(pole) then job.sources[#job.sources + 1] = u end
  return COLLECT_COST
end

function PHASES.reach(job)
  local u = job.queue[job.head]
  if not u then
    if job.count >= #job.order then job.phase = "done" return 1 end
    start_queue(job, "hops")
    for _, s in pairs(job.sources) do job.hops[s] = 0; job.queue[#job.queue + 1] = s end
    return #job.sources
  end
  job.head = job.head + 1
  for v, origin in pairs(job.adj[u]) do
    if origin == PLAYER and job.adj[v] then reach(job, v) end
  end
  return 1
end

function PHASES.hops(job)
  local u = job.queue[job.head]
  if not u then job.phase, job.head = "heap", 1 return 1 end
  job.head = job.head + 1
  for v in pairs(job.adj[u]) do
    if job.adj[v] and not job.hops[v] then
      job.hops[v] = job.hops[u] + 1
      job.queue[#job.queue + 1] = v
    end
  end
  return 1
end

function PHASES.heap(job)
  local u = job.order[job.head]
  if not u then start_queue(job, "link") return 1 end
  job.head = job.head + 1
  if job.reached[u] and job.hops[u] then push_links(job, u) end
  return 1
end

function PHASES.link(job)
  -- prima si completa il gruppo appena attaccato, poi si sceglie il collegamento dopo
  local u = job.queue[job.head]
  if u then
    job.head = job.head + 1
    for v, origin in pairs(job.adj[u]) do
      if origin == PLAYER and job.adj[v] then reach(job, v) end
    end
    if job.hops[u] then push_links(job, u) end
    return 2
  end
  local link = #job.heap > 0 and pop(job.heap)
  if not link then job.phase = "done" return 1 end
  if job.reached[link.to] then return 1 end
  show_link(job, link)
  reach(job, link.to)
  return COLLECT_COST
end

-- Ricalcolo completo e immediato di una rete (per le prove; in gioco si usa mark).
function M.fix_network(start)
  if not (start and start.valid and start.type == "electric-pole") then return end
  local job = new_job(start)
  while job.phase ~= "done" do PHASES[job.phase](job) end
end

-- Prossimo palo segnato ancora valido, tolto dall'elenco.
local function next_dirty()
  for u, d in pairs(storage.wires_dirty or {}) do
    storage.wires_dirty[u] = nil
    if d.pole.valid then return d.pole end
  end
end

-- Porta avanti i lavori in attesa, fino al tetto di questo tick.
function M.step()
  local left = BUDGET
  while left > 0 do
    local job = storage.wires_job
    if not job then
      local pole = next_dirty()
      if not pole then return end
      storage.wires_job_id = (storage.wires_job_id or 0) + 1
      job = new_job(pole)
      job.id = storage.wires_job_id
      storage.wires_job = job
    end
    left = left - PHASES[job.phase](job)
    if job.phase == "done" then storage.wires_job = nil end
  end
end

function M.busy()
  return storage.wires_job ~= nil or next(storage.wires_dirty or {}) ~= nil
end

-- Pali che alimentano una fonte (per ricalcolare quando la fonte nasce o sparisce).
local function poles_around(entity)
  local list = {}
  for _, pole in pairs(entity.surface.find_entities_filtered({type = "electric-pole",
      position = entity.position, radius = MAX_SUPPLY, force = entity.force})) do
    local b = supply_box(pole)
    local p = entity.position
    if p.x >= b[1][1] and p.x <= b[2][1] and p.y >= b[1][2] and p.y <= b[2][2] then
      list[#list + 1] = pole
    end
  end
  return list
end

local function is_source(entity)
  for _, t in pairs(SOURCE_TYPES) do if entity.type == t then return true end end
  return false
end

function M.process_pending()
  local pending = storage.wires_pending
  if pending and #pending > 0 then
    storage.wires_pending = {}
    for _, pole in pairs(pending) do
      if pole.valid then
        M.ensure_visible(pole)
        mark(pole)
      end
    end
  end
  M.step()
end

local function queue(poles)
  storage.wires_pending = storage.wires_pending or {}
  for _, pole in pairs(poles) do storage.wires_pending[#storage.wires_pending + 1] = pole end
end

-- Palo posato: il suo filo visibile subito, il controllo della rete nei tick successivi.
function M.pole_placed(pole)
  M.on_pole_built(pole)
  mark(pole)
end

function M.register()
  local filter = {{filter = "type", type = "electric-pole"}}
  for _, t in pairs(SOURCE_TYPES) do filter[#filter + 1] = {filter = "type", type = t} end
  local function on_built(e)
    local entity = e.entity or e.destination
    if not (entity and entity.valid) then return end
    if entity.type == "electric-pole" then
      M.pole_placed(entity)
    elseif is_source(entity) then
      queue(poles_around(entity))
    end
  end
  for _, ev in pairs({defines.events.on_built_entity, defines.events.on_robot_built_entity,
                      defines.events.script_raised_built, defines.events.script_raised_revive,
                      defines.events.on_entity_cloned}) do
    script.on_event(ev, on_built, filter)
  end
  local function on_removed(e)
    local entity = e.entity
    if not (entity and entity.valid) then return end
    if entity.type == "electric-pole" then
      M.on_pole_removed(entity)
    elseif is_source(entity) then
      queue(poles_around(entity))   -- ricalcolo al tick dopo, a fonte sparita
    end
  end
  for _, ev in pairs({defines.events.on_player_mined_entity, defines.events.on_robot_mined_entity,
                      defines.events.on_entity_died, defines.events.script_raised_destroy}) do
    script.on_event(ev, on_removed, filter)
  end
  script.on_event(defines.events.on_tick, M.process_pending)
end

return M
