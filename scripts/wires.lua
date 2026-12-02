-- Un solo filo visibile per ogni palo posato, collegamenti logici identici al vanilla
-- (docs/rete-elettrica.md, richiesta del 2026-12-03).
--
-- Il gioco collega il palo appena costruito come nel vanilla (fino a 5 fili). Subito dopo
-- si tiene visibile solo il filo verso il palo collegato piu vicino; gli altri fili nuovi
-- vengono staccati e ricollegati con origine "script", che il gioco non disegna mai.
-- Le reti, la ridondanza e il comportamento alla demolizione restano quelli vanilla.
--
-- Prima prova scartata: auto_connect_up_to_n_wires = 1 nel prototipo. Il limite vale anche
-- per il palo di arrivo, quindi un palo in fila restava senza filo visibile, e i
-- collegamenti aggiunti da script lasciavano reti divise (tests/scenario/wire-rules).

local M = {}

local COPPER = defines.wire_connector_id.pole_copper
local PLAYER = defines.wire_origin.player
local SCRIPT = defines.wire_origin.script

local function dist2(a, b)
  return (a.position.x - b.position.x) ^ 2 + (a.position.y - b.position.y) ^ 2
end

function M.hide_extra(pole)
  if not (pole and pole.valid and pole.type == "electric-pole") then return end
  local own = pole.get_wire_connector(COPPER, false)
  if not own then return end
  local visible = {}
  for _, c in pairs(own.connections) do
    if c.origin == PLAYER then visible[#visible + 1] = c.target end
  end
  if #visible <= 1 then return end
  table.sort(visible, function(a, b) return dist2(pole, a.owner) < dist2(pole, b.owner) end)
  for i = 2, #visible do
    local target = visible[i]
    own.disconnect_from(target, PLAYER)
    own.connect_to(target, false, SCRIPT)
  end
end

function M.register()
  local filter = {{filter = "type", type = "electric-pole"}}
  local function on_built(e) M.hide_extra(e.entity or e.destination) end
  for _, ev in pairs({defines.events.on_built_entity, defines.events.on_robot_built_entity,
                      defines.events.script_raised_built, defines.events.script_raised_revive,
                      defines.events.on_entity_cloned}) do
    script.on_event(ev, on_built, filter)
  end
end

return M
