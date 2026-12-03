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
--  4. Seguendo i fili visibili si arriva a una fonte di energia: vedi fix_network.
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

local function supply_box(pole)
  local d = pole.prototype.get_supply_area_distance(pole.quality)
  local p = pole.position
  return {{p.x - d, p.y - d}, {p.x + d, p.y + d}}
end

local function is_source_pole(pole)
  return pole.surface.count_entities_filtered({area = supply_box(pole), type = SOURCE_TYPES,
                                               limit = 1}) > 0
end

-- Tutti i pali della rete di `start`, seguendo i collegamenti di rame (visibili e no).
local function network_poles(start)
  local seen, list, queue, head = {[start.unit_number] = true}, {start}, {start}, 1
  while head <= #queue do
    local pole = queue[head]; head = head + 1
    local _, conns = connections(pole)
    for _, c in pairs(conns) do
      local other = c.target.owner
      if other.type == "electric-pole" and not seen[other.unit_number] then
        seen[other.unit_number] = true
        list[#list + 1] = other
        queue[#queue + 1] = other
      end
    end
  end
  return list
end

function M.fix_network(start)
  if not (start and start.valid and start.type == "electric-pole") then return end
  local poles = network_poles(start)
  local by_unit, source = {}, {}
  local queue, head, hops = {}, 1, {}
  for _, pole in pairs(poles) do
    by_unit[pole.unit_number] = pole
    if is_source_pole(pole) then
      source[pole.unit_number] = true
      hops[pole.unit_number] = 0
      queue[#queue + 1] = pole
    end
  end
  if #queue == 0 then return end          -- rete senza fonti: niente da fare
  -- distanza dalla fonte in numero di collegamenti (tutti i fili)
  while head <= #queue do
    local pole = queue[head]; head = head + 1
    local _, conns = connections(pole)
    for _, c in pairs(conns) do
      local u = c.target.owner.unit_number
      if by_unit[u] and hops[u] == nil then
        hops[u] = hops[pole.unit_number] + 1
        queue[#queue + 1] = by_unit[u]
      end
    end
  end
  -- gruppi uniti da fili visibili (union-find)
  local parent = {}
  local function find(u)
    while parent[u] and parent[u] ~= u do u = parent[u] end
    return u
  end
  local function union(a, b) parent[find(a)] = find(b) end
  for u in pairs(by_unit) do parent[u] = u end
  for u, pole in pairs(by_unit) do
    local _, conns = connections(pole)
    for _, c in pairs(conns) do
      local v = c.target.owner.unit_number
      if c.origin == PLAYER and by_unit[v] then union(u, v) end
    end
  end
  -- finche esiste un gruppo senza fonte, si rende visibile il collegamento migliore
  for _ = 1, #poles do
    local has_source = {}
    for u in pairs(source) do has_source[find(u)] = true end
    local best, best_score
    for u, pole in pairs(by_unit) do
      if not has_source[find(u)] then
        local own, conns = connections(pole)
        for _, c in pairs(conns) do
          local v = c.target.owner.unit_number
          if c.origin == SCRIPT and by_unit[v] and find(v) ~= find(u) and hops[v] then
            local score = hops[v] * 1e6 + dist2(pole, by_unit[v])
            if not best_score or score < best_score then
              best, best_score = {own = own, target = c.target, u = u, v = v}, score
            end
          end
        end
      end
    end
    if not best then break end
    set_origin(best.own, best.target, SCRIPT, PLAYER)
    union(best.u, best.v)
  end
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
  if not pending or #pending == 0 then return end
  storage.wires_pending = {}
  local done = {}
  for _, pole in pairs(pending) do
    M.ensure_visible(pole)
    if pole.valid then
      local net = pole.electric_network_id
      if net and not done[net] then
        done[net] = true
        M.fix_network(pole)
      end
    end
  end
end

local function queue(poles)
  storage.wires_pending = storage.wires_pending or {}
  for _, pole in pairs(poles) do storage.wires_pending[#storage.wires_pending + 1] = pole end
end

function M.register()
  local filter = {{filter = "type", type = "electric-pole"}}
  for _, t in pairs(SOURCE_TYPES) do filter[#filter + 1] = {filter = "type", type = t} end
  local function on_built(e)
    local entity = e.entity or e.destination
    if not (entity and entity.valid) then return end
    if entity.type == "electric-pole" then
      M.on_pole_built(entity)
      M.fix_network(entity)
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
