-- Spia di stato delle cabine (docs/rete-elettrica.md).
--
-- Ogni cabina (palo piccolo, palo medio, sottostazione) ha un sensore nascosto
-- `ir-pole-sensor` nella stessa posizione, che consuma 1 kW dalla rete. Dal livello
-- del suo serbatoio si ricava lo stato: pieno = riceve energia (verde), a meta =
-- energia scarsa (giallo), vuoto = nessuna energia (rosso). La spia e un cerchio
-- disegnato con l'API di rendering sul punto del modello (sprites.lua -> points),
-- piu un alone di luce perche si veda di notte. Aggiornamento ogni secondo, a lotti.

local M = {}

local SENSOR = "ir-pole-sensor"
local CABINS = {"small-electric-pole", "medium-electric-pole", "substation"}
local GREEN_ABOVE, RED_BELOW = 0.9, 0.1
local UPDATE_EVERY = 10      -- tick tra un lotto e il successivo
local BATCHES = 6            -- lotti per ciclo: ogni cabina ogni 60 tick
local COLORS = {
  green = {0.17, 1.0, 0.42},   -- #2bff6a, guida di stile: lavora
  yellow = {1.0, 0.69, 0.13},  -- #ffb020: attesa / energia scarsa
  red = {1.0, 0.23, 0.19},     -- #ff3b30: problema
}

local is_cabin, light_point = {}, {}
for _, name in pairs(CABINS) do
  is_cabin[name] = true
  local ok, s = pcall(require, "graphics/entity/" .. name .. "/sprites")
  light_point[name] = ok and s.points and s.points.status_light.screen or {0, -0.5}
end
M.names = CABINS

local function data() return storage.cabins end

local function state_of(sensor)
  if not (sensor and sensor.valid) then return "red" end
  local level = sensor.energy / sensor.electric_buffer_size
  if level > GREEN_ABOVE then return "green" end
  if level < RED_BELOW then return "red" end
  return "yellow"
end

local function paint(entry, state)
  if entry.state == state then return end
  entry.state = state
  local c = COLORS[state]
  if entry.dot and entry.dot.valid then entry.dot.color = c end
  if entry.glow and entry.glow.valid then entry.glow.color = c end
end

function M.add(pole)
  if not (pole and pole.valid and is_cabin[pole.name]) then return end
  local d = data()
  if d.list[pole.unit_number] then return end
  local sensor = pole.surface.create_entity({name = SENSOR, position = pole.position, force = pole.force})
  local offset = light_point[pole.name]
  local target = {entity = pole, offset = offset}
  local entry = {
    pole = pole,
    sensor = sensor,
    dot = rendering.draw_circle({color = COLORS.red, radius = 0.07, filled = true, target = target,
                                 surface = pole.surface, render_layer = "higher-object-under"}),
    glow = rendering.draw_light({sprite = "utility/light_small", scale = 0.35, intensity = 0.7,
                                 color = COLORS.red, target = target, surface = pole.surface}),
    state = "red",
  }
  d.list[pole.unit_number] = entry
  d.count = d.count + 1
  -- prima lettura poco dopo, quando il sensore ha avuto il tempo di riempirsi
  d.pending[#d.pending + 1] = {unit = pole.unit_number, at = game.tick + 15}
  script.register_on_object_destroyed(pole)
end

function M.remove(unit_number)
  local d = data()
  local entry = d.list[unit_number]
  if not entry then return end
  for _, k in pairs({"dot", "glow"}) do
    if entry[k] and entry[k].valid then entry[k].destroy() end
  end
  if entry.sensor and entry.sensor.valid then entry.sensor.destroy() end
  d.list[unit_number] = nil
  d.count = d.count - 1
  if d.cursor == unit_number then d.cursor = nil end
end

-- Aggiorna un lotto: circa count / BATCHES cabine, riprendendo da dove si era fermato.
function M.update_batch()
  local d = data()
  local todo = math.ceil(d.count / BATCHES)
  local key = d.cursor
  for _ = 1, todo do
    local entry
    key, entry = next(d.list, key)
    if not key then break end
    if entry.pole.valid then paint(entry, state_of(entry.sensor)) else M.remove(key) end
  end
  d.cursor = key
  -- cabine appena costruite
  if #d.pending > 0 then
    local keep = {}
    for _, p in pairs(d.pending) do
      if game.tick >= p.at then
        local entry = d.list[p.unit]
        if entry and entry.pole.valid then paint(entry, state_of(entry.sensor)) end
      else keep[#keep + 1] = p end
    end
    d.pending = keep
  end
end

-- Toglie tutto e ricostruisce da zero: partite gia esistenti e cambi di mod.
function M.rebuild()
  if storage.cabins then
    for unit in pairs(storage.cabins.list) do M.remove(unit) end
  end
  storage.cabins = {list = {}, count = 0, pending = {}, cursor = nil}
  for _, surface in pairs(game.surfaces) do
    for _, s in pairs(surface.find_entities_filtered({name = SENSOR})) do s.destroy() end
    for _, pole in pairs(surface.find_entities_filtered({name = CABINS})) do M.add(pole) end
  end
end

function M.register(events)
  local filter = {}
  for _, name in pairs(CABINS) do filter[#filter + 1] = {filter = "name", name = name} end
  local function on_built(e) M.add(e.entity or e.destination) end
  for _, ev in pairs({defines.events.on_built_entity, defines.events.on_robot_built_entity,
                      defines.events.script_raised_built, defines.events.script_raised_revive,
                      defines.events.on_entity_cloned}) do
    script.on_event(ev, on_built, filter)
  end
  script.on_event(defines.events.on_object_destroyed, function(e)
    if e.useful_id then M.remove(e.useful_id) end
  end)
  script.on_nth_tick(UPDATE_EVERY, M.update_batch)
end

-- Interfaccia di sola lettura per gli scenari di prova: stato di ogni cabina e numero
-- di sensori esistenti.
remote.add_interface("industrial-reskin", {
  cabin_states = function()
    local out = {}
    for unit, entry in pairs(storage.cabins and storage.cabins.list or {}) do
      if entry.pole.valid then
        out[#out + 1] = {unit = unit, name = entry.pole.name, x = entry.pole.position.x,
                         y = entry.pole.position.y, state = entry.state}
      end
    end
    return out
  end,
  sensor_count = function()
    local n = 0
    for _, surface in pairs(game.surfaces) do n = n + surface.count_entities_filtered({name = SENSOR}) end
    return n
  end,
})

return M
