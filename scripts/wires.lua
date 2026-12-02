-- Fili dei pali: pochi fili visibili, collegamenti logici identici al vanilla
-- (docs/rete-elettrica.md, richieste del 2026-12-03).
--
-- Regole:
--  1. Il gioco collega i pali come nel vanilla (fino a 5 fili).
--  2. Quando si costruisce un palo, dei suoi fili nuovi resta visibile solo quello verso il
--     palo collegato piu vicino; gli altri vengono staccati e ricollegati con origine
--     "script", che il gioco non disegna mai.
--  3. Invariante: ogni palo che ha almeno un collegamento ha almeno un filo visibile. Se
--     non ne ha, si rende visibile il collegamento verso il palo collegato piu vicino.
--     Si controlla dopo ogni costruzione (palo nuovo e suoi vicini) e dopo ogni
--     demolizione (vicini del palo tolto, al tick successivo, quando il gioco li ha gia
--     ricollegati fra loro).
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

function M.process_pending()
  local pending = storage.wires_pending
  if not pending or #pending == 0 then return end
  storage.wires_pending = {}
  for _, pole in pairs(pending) do M.ensure_visible(pole) end
end

function M.register()
  local filter = {{filter = "type", type = "electric-pole"}}
  local function on_built(e) M.on_pole_built(e.entity or e.destination) end
  for _, ev in pairs({defines.events.on_built_entity, defines.events.on_robot_built_entity,
                      defines.events.script_raised_built, defines.events.script_raised_revive,
                      defines.events.on_entity_cloned}) do
    script.on_event(ev, on_built, filter)
  end
  local function on_removed(e) M.on_pole_removed(e.entity) end
  for _, ev in pairs({defines.events.on_player_mined_entity, defines.events.on_robot_mined_entity,
                      defines.events.on_entity_died, defines.events.script_raised_destroy}) do
    script.on_event(ev, on_removed, filter)
  end
  script.on_event(defines.events.on_tick, M.process_pending)
end

return M
