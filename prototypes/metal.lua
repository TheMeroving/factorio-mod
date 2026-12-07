-- Entita in metallo (scelte dei lotti 1-4, docs/brief.md): sprite generati da
-- tools/blender/metal*.py. Solo immagini, mai il gameplay.
-- Ogni graphics/entity/<nome>/sprites.lua ha un pezzo per orientamento (color, shadow, glow)
-- e, se qualcosa si muove, la toppa animata <orientamento>_anim.

local M = {}
local DIRS = {"north", "east", "south", "west"}
local EMPTY = {filename = "__core__/graphics/empty.png", priority = "extra-high", width = 1, height = 1}
M.EMPTY = EMPTY

local function copy(t, extra)
  local o = table.deepcopy(t)
  for k, v in pairs(extra or {}) do o[k] = v end
  return o
end

function M.sprites(name) return require("graphics/entity/" .. name .. "/sprites") end

-- Sprite fermo: solo i campi validi per Sprite.
local function still(l, extra)
  if not l then return nil end
  local o = {filename = l.filename, filenames = l.filenames, lines_per_file = l.lines_per_file, priority = l.priority, width = l.width, height = l.height, shift = l.shift,
             scale = l.scale, draw_as_shadow = l.draw_as_shadow, draw_as_glow = l.draw_as_glow, blend_mode = l.blend_mode}
  for k, v in pairs(extra or {}) do o[k] = v end
  return o
end
M.still = still

-- Animazione di una macchina: base ferma, toppa animata e ombra con lo stesso numero di frame.
function M.body(s, part, anim_part, speed)
  local p, a = s[part], s[anim_part or (part .. "_anim")]
  local n = a and a.color and a.color.frame_count or 1
  local rep = n > 1 and n or nil
  local layers = {still(p.color, {repeat_count = rep})}
  if rep then layers[2] = copy(a.color) end
  if p.shadow then layers[#layers + 1] = still(p.shadow, {repeat_count = rep}) end
  if speed then for _, l in pairs(layers) do l.animation_speed = speed end end
  return {layers = layers}
end

-- Immagine ferma (senza toppa).
function M.picture(s, part)
  local p = s[part or "body"]
  return {layers = {still(p.color), still(p.shadow)}}
end

-- Animazione intera di uno strato (frame_count dal foglio), con campi in piu.
function M.anim(l, extra)
  local o = still(l, extra)
  o.frame_count, o.line_length = l.frame_count, l.line_length
  return o
end

-- Sprite a tante direzioni (radar, veicoli): una casella del foglio per direzione.
function M.rotated(l, extra)
  local o = still(l, extra)
  o.direction_count, o.line_length = extra and extra.direction_count or l.frame_count, l.line_length
  o.apply_projection, o.allow_low_quality_rotation = false, true
  return o
end

function M.four(s, anim_from, speed)
  local o = {}
  for _, d in pairs(DIRS) do o[d] = M.body(s, d, anim_from and (anim_from .. "_anim") or nil, speed) end
  return o
end

-- Strato caldo: immagine e luce, come fa il gioco base con le parti roventi.
function M.hot(l, shift)
  local a = still(l, {draw_as_glow = false, blend_mode = "additive", shift = shift or l.shift})
  return {layers = {a, copy(a, {draw_as_light = true})}}
end

function M.icon(name, type_name, icon)
  for _, proto in pairs({data.raw["item"][name] or false, data.raw[type_name][name] or false,
                         (data.raw["item-with-entity-data"] or {})[name] or false,
                         (data.raw["rail-planner"] or {})[name] or false}) do
    if proto then proto.icon, proto.icon_size, proto.icons = icon.filename, icon.size, nil end
  end
end

local function entity(type_name, name, fn)
  local proto = data.raw[type_name] and data.raw[type_name][name]
  if not proto then return end
  local found, s = pcall(M.sprites, name)
  if not found then log("[industrial-reskin] sprite mancanti: " .. name) return end
  fn(proto, s)
  if s.icon then M.icon(name, type_name, s.icon) end
  log("[industrial-reskin] grafica nuova: " .. name)
end
M.entity = entity

---------------------------------------------------------------------------
-- Lotto 1: energia e fluidi
---------------------------------------------------------------------------
entity("solar-panel", "solar-panel", function(e, s)
  e.picture = M.picture(s)
  e.overlay = nil
end)

entity("accumulator", "accumulator", function(e, s)
  local g = e.chargable_graphics
  g.picture = M.picture(s)
  -- in carica e in scarica: le barre e le spie accese
  g.charge_animation = {layers = {still(s.body.color), still(s.body.shadow), still(s.body.glow)}}
  g.discharge_animation = table.deepcopy(g.charge_animation)
end)

entity("generator", "steam-turbine", function(e, s)
  for _, d in pairs({"north", "east"}) do e.pictures[d] = {animation = M.body(s, d)} end
  for _, smoke in pairs(e.smoke or {}) do
    smoke.north_position, smoke.east_position = {0.0, -1.5}, {1.2, -1.2}
  end
end)

entity("boiler", "heat-exchanger", function(e, s)
  local heat = {}
  for _, d in pairs(DIRS) do
    e.pictures[d] = {structure = M.picture(s, d)}
    heat[d] = M.hot(s[d].glow)
  end
  e.energy_source.heat_picture = heat
  -- la presa del calore e nel modello: niente tappi del gioco base
  e.energy_source.pipe_covers, e.energy_source.heat_pipe_covers = nil, nil
end)

entity("heat-pipe", "heat-pipe", function(e, s)
  -- l'asse (quota 0,2) cade sul centro della casella, come i tubi
  local lift = 0.2 * 0.70711
  local function at(l) return {l.shift[1], l.shift[2] + lift} end
  for key in pairs(e.connection_sprites) do
    local p = s[key]
    e.connection_sprites[key] = {{layers = {still(p.color, {shift = at(p.color)}), still(p.shadow, {shift = at(p.shadow)})}}}
    e.heat_glow_sprites[key] = {p.glow and M.hot(p.glow, at(p.glow)) or EMPTY}
  end
end)

entity("reactor", "nuclear-reactor", function(e, s)
  e.picture = M.picture(s)
  e.lower_layer_picture, e.heat_lower_layer_picture = nil, nil
  e.connection_patches_connected, e.connection_patches_disconnected = nil, nil
  e.heat_connection_patches_connected, e.heat_connection_patches_disconnected = nil, nil
  e.heat_buffer.heat_picture = M.hot(s.body.glow)
  e.working_light_picture = still(s.body.glow)
end)

entity("pump", "pump", function(e, s)
  e.animations = M.four(s)
  e.glass_pictures, e.fluid_animation = nil, nil
end)

entity("mining-drill", "pumpjack", function(e, s)
  local normal, flipped = {}, {}
  for _, d in pairs(DIRS) do
    normal[d] = M.body(s, d, "north_anim", 0.5)
    flipped[d] = M.body(s, d .. "_flipped", "north_anim", 0.5)
  end
  e.graphics_set = {animation = normal}
  e.graphics_set_flipped = {animation = flipped}
end)

-- Luci delle macchine mentre lavorano, una per orientamento.
function M.glow_four(s)
  local w = {fadeout = true}
  for _, d in pairs(DIRS) do w[d .. "_animation"] = still(s[d].glow) end
  return w
end

entity("assembling-machine", "oil-refinery", function(e, s)
  e.graphics_set = {animation = M.four(s, "north", 0.5), working_visualisations = {M.glow_four(s)}}
end)

entity("assembling-machine", "chemical-plant", function(e, s)
  -- resta il fumo colorato della ricetta, spostato sopra i due reattori
  local keep = {M.glow_four(s)}
  for _, w in pairs(e.graphics_set.working_visualisations) do
    if w.apply_recipe_tint == "tertiary" or w.apply_recipe_tint == "quaternary" then
      for _, d in pairs(DIRS) do w[d .. "_position"] = {-0.68, -2.2} end
      keep[#keep + 1] = w
    end
  end
  e.graphics_set = {animation = M.four(s, "north", 0.5), working_visualisations = keep}
end)

---------------------------------------------------------------------------
-- Lotto 2: macchine medie e grandi
---------------------------------------------------------------------------
entity("furnace", "steel-furnace", function(e, s)
  local floor_light = e.graphics_set.working_visualisations[4]      -- chiarore sul terreno davanti alla bocca
  e.graphics_set = {animation = M.picture(s), working_visualisations = {
    {fadeout = true, effect = "flicker", animation = still(s.body.glow)}, floor_light}}
end)

entity("furnace", "electric-furnace", function(e, s)
  e.graphics_set = {animation = M.body(s, "body", nil, 0.5), working_visualisations = {
    {fadeout = true, effect = "flicker", animation = still(s.body.glow)}}}
end)

entity("assembling-machine", "centrifuge", function(e, s)
  e.graphics_set = {animation = M.picture(s), working_visualisations = {
    e.graphics_set.working_visualisations[1],                       -- luce verde sul terreno
    {fadeout = true, effect = "uranium-glow", animation = M.anim(s.body.glow, {animation_speed = 0.4})}}}
end)

entity("lab", "lab", function(e, s)
  local on = M.body(s, "body", nil, 0.5)
  on.layers[#on.layers + 1] = M.anim(s.body.glow, {animation_speed = 0.5})
  e.on_animation, e.off_animation = on, M.picture(s)
end)

entity("radar", "radar", function(e, s)
  -- la base sta negli stessi strati della testa (lo stesso file ripetuto per ogni verso): sotto, come
  -- integration_patch, le ombre le passerebbero sopra
  local function fixed(l)
    local o, files = M.rotated(l, {direction_count = s.head.color.frame_count}), {}
    for k = 1, o.direction_count do files[k] = l.filename end
    o.filename, o.filenames, o.line_length, o.lines_per_file = nil, files, 1, 1
    return o
  end
  e.pictures = {layers = {fixed(s.base.shadow), M.rotated(s.head.shadow), fixed(s.base.color), M.rotated(s.head.color)}}
  e.integration_patch = nil
end)

entity("beacon", "beacon", function(e, s)
  local light = M.anim(s.base.glow, {animation_speed = 0.5, draw_as_glow = false})
  local cards = {}
  for k = 1, 2 do
    local c = still(s["card" .. k].color)
    cards[k] = {{apply_module_tint = "primary", render_layer = "object", secondary_draw_order = 1, pictures = {c, c, c}}}
  end
  local g = e.graphics_set
  g.animation_list = {
    {render_layer = "object", always_draw = true, animation = {layers = {still(s.base.color), still(s.base.shadow)}}},
    {render_layer = "object", secondary_draw_order = 1, apply_tint = true, always_draw = false, animation = light},
    {render_layer = "object", secondary_draw_order = 1, apply_tint = true, always_draw = false, animation = copy(light, {draw_as_light = true})},
  }
  g.no_modules_tint = {0.3, 0.8, 1}
  g.module_visualisations = {{art_style = "vanilla", use_for_empty_slots = false, tier_offset = 0, slots = cards}}
end)

entity("lamp", "small-lamp", function(e, s)
  e.picture_off = M.picture(s)
  e.picture_on = still(s.body.glow, {draw_as_glow = false})
end)

entity("roboport", "roboport", function(e, s)
  e.base = {layers = {still(s.base.color), still(s.base.shadow)}}
  e.base_patch = EMPTY
  e.base_animation = M.anim(s.base.glow, {animation_speed = 0.2})
  e.door_animation_up = M.anim(s.door.color)                        -- iride intera
  e.door_animation_down = copy(EMPTY, {frame_count = 1, repeat_count = 16})
  e.charging_offsets = s.charge
  e.stationing_offset = {s.station[1], s.station[2] + 0.1}
end)

entity("rocket-silo", "rocket-silo", function(e, s)
  e.shadow_sprite = still(s.body.shadow)
  e.hole_sprite = still(s.hole.color)
  e.hole_light_sprite = still(s.hole.glow, {draw_as_glow = false, blend_mode = "additive", tint = {1, 1, 1, 0}})
  e.door_back_sprite, e.door_front_sprite = still(s.door_back.color), still(s.door_front.color)
  e.door_back_open_offset, e.door_front_open_offset = {0, -2.25}, {0, 2.25}
  e.base_day_sprite, e.base_front_sprite = still(s.base.color), still(s.front.color)
  e.red_lights_back_sprites = {layers = {still(s.red_back.glow)}}
  e.red_lights_front_sprites = {layers = {still(s.red_front.glow)}}
  e.rocket_shadow_overlay_sprite = EMPTY
  e.rocket_glow_overlay_sprite = still(s.light, {blend_mode = "additive"})
  e.satellite_animation = EMPTY
  e.arm_01_back_animation = M.anim(s.arm1.color, {animation_speed = 0.2})
  e.arm_02_right_animation = M.anim(s.arm2.color, {animation_speed = 0.2})
  e.arm_03_front_animation = M.anim(s.arm3.color, {animation_speed = 0.2})
  e.working_sound.sound_accents = nil                               -- colpi legati all'animazione del gioco base
  e.hole_clipping_box = {{-s.hole_r, s.hole_y[1] + 0.3}, {s.hole_r, s.hole_y[2]}}
  e.graphics_set = {working_visualisations = {
    {render_layer = "object", always_draw = true, secondary_draw_order = 30, animation = M.anim(s.fans.color, {animation_speed = 0.5})},
    {render_layer = "object", fadeout = true, secondary_draw_order = 31, animation = still(s.lights.glow)},
  }}
end)

entity("cargo-landing-pad", "cargo-landing-pad", function(e, s)
  e.graphics_set.picture = {{render_layer = "object", layers = {still(s.body.color), still(s.body.shadow), still(s.body.glow)}}}
  e.graphics_set.animation = s.body_anim and M.anim(s.body_anim.color, {animation_speed = 0.5}) or nil
  e.robot_door = nil
  -- Portello a due ante nel centro della H: il fondo (ante e pozzo) sta sotto la capsula,
  -- il labbro anteriore del ponte sopra, cosi la capsula sparisce dietro il bordo del pozzo.
  local station, giga = e.cargo_station_parameters, e.cargo_station_parameters.giga_hatch_definitions[1]
  -- Il gioco chiude il portello mentre la capsula scende: le ante si muovono solo nel primo tratto
  -- dell'animazione (l'ultimo in chiusura), quando la capsula e gia sparita.
  local n, seq = s.hatch.color.frame_count, {}
  for i = 1, 48 do seq[i] = math.min(i, n) end
  giga.hatch_graphics_back = {layers = {M.anim(s.hatch.color, {frame_sequence = seq}), M.anim(s.hatch.glow, {frame_sequence = seq})}}
  giga.hatch_render_layer_back = "cargo-hatch"
  giga.hatch_graphics_front = still(s.lip.color, {frame_count = 1, repeat_count = #seq})
  giga.hatch_render_layer_front = "higher-object-above"
  local x, y, front = s.hatch_centre[1], s.hatch_centre[2], s.hatch_front
  local base = 1.2                                   -- dal centro della capsula al suo fondo
  for _, hatch in pairs(station.hatch_definitions) do
    hatch.offset = {x, y - base}
    hatch.entering_render_layer = "higher-object-under"
    hatch.sky_slice_height = base - 0.1              -- da qui in giu la capsula passa sotto il labbro
    hatch.slice_height = front + 0.3 - (y - base)    -- taglio nascosto dal labbro
    hatch.travel_height = (base + 1.35 + front - y) / (1 - n / #seq)   -- punta sotto il bordo prima che le ante partano
    hatch.hatch_opening_ticks = 140                  -- 80 nel gioco base: stessa velocita dell'arrivo
    hatch.pod_shadow_offset = {0, 0}
    hatch.illumination_graphic_index = nil           -- luce disegnata per la botola del gioco base
  end
end)

-- Razzo in partenza: la capsula e disegnata dentro, nel punto dove il gioco aggancia la sua entita.
entity("rocket-silo-rocket", "rocket-silo-rocket", function(e, s)
  e.rocket_sprite = {layers = {still(s.body.color, {dice_y = 4}), still(s.hot.color, {dice_y = 4, draw_as_glow = true, blend_mode = "additive"})}}
  e.rocket_shadow_sprite = still(s.ground.shadow)
  e.rocket_flame_animation = M.anim(s.flame.color, {draw_as_glow = true, blend_mode = "additive", animation_speed = 0.5})
end)

-- Capsula: stessi indici e numeri di frame del gioco base, perche li usano le sequenze di volo.
entity("cargo-pod", "cargo-pod", function(e, s)
  local add = {blend_mode = "additive", draw_as_glow = true}        -- riflesso del getto e spia, visibili di notte
  local jet = {blend_mode = "additive", draw_as_glow = true, animation_speed = 0.5, flags = {"group=procession", "linear-minification", "linear-magnification"}}
  local new = {
    [0] = {sprite = still(s.closed.color)}, [2] = {sprite = still(s.closed_hot.color, add)},
    [6] = {sprite = still(s.ground.shadow)},
    [9] = {animation = M.anim(s.opening.color)}, [10] = {animation = M.anim(s.opening_hot.color, add)},
    [13] = {animation = M.anim(s.landing.color)}, [14] = {animation = M.anim(s.landing_hot.color, add)},
    [200] = {animation = M.anim(s.jet.color, jet)}, [201] = {animation = M.anim(s.ignition.color, jet)},
  }
  -- aperta e ferma: primo frame dell'atterraggio
  new[4], new[5] = {sprite = still(s.landing.color)}, {sprite = still(s.landing_hot.color, add)}
  for _, g in pairs(e.procession_graphic_catalogue) do
    local n = new[g.index]
    if n then g.sprite, g.animation = n.sprite, n.animation end
  end
  local page = data.raw.sprite["cargo-pod-factoriopedia"]
  if page then
    page.layers, page.filename, page.width, page.height, page.shift, page.scale = {still(s.closed.color)}, nil, nil, nil, nil, nil
  end
  -- posata a terra quando non c'e una piazzola, smontata e relitto
  local box = data.raw["temporary-container"]["cargo-pod-container"]
  if box then
    box.picture = {layers = {still(s.landed.color), still(s.landed.shadow)}}
    box.icon, box.icon_size, box.icons = s.icon.filename, s.icon.size, nil
  end
  local fall = data.raw.explosion["cargo-pod-container-explosion"]
  if fall then fall.animations = {layers = {M.anim(s.fall.shadow, {animation_speed = 0.5}), M.anim(s.fall.color, {animation_speed = 0.5})}} end
  local wreck = data.raw.corpse["cargo-pod-container-remnants"]
  if wreck then                                      -- i relitti stanno sotto lo strato delle ombre: ombra fusa, prima del corpo
    wreck.animation = {layers = {still(s.wreck.shadow, {direction_count = 1, draw_as_shadow = false, tint = {0, 0, 0, 0.5}}), still(s.wreck.color, {direction_count = 1})}}
  end
end)

-- Robot: fogli ordinati per verso (16) e poi per frame. Il gioco anima solo la posa di lavoro:
-- in volo e da fermo c'e un frame solo, con la girante sfocata dal movimento.
local function robot(name, poses)
  entity(name, name, function(e, s)
    local function turn(part, speed)
      local layers = {}
      for _, l in ipairs({s[part].color, s[part].glow}) do
        layers[#layers + 1] = still(l, {direction_count = 16, frame_count = l.frame_count / 16, line_length = l.line_length, animation_speed = speed})
      end
      return {layers = layers}
    end
    for field, part in pairs(poses) do
      e[field] = turn(part, 0.5)
      local l = s[part .. "_shadow"].shadow
      e["shadow_" .. field] = still(l, {direction_count = 16, line_length = l.line_length, repeat_count = s[part].color.frame_count / 16})
    end
    -- abbattuto: gira su se stesso cadendo (un frame per verso), poi il relitto
    local fall = data.raw["optimized-particle"][name .. "-dying-particle"]
    if fall then
      local l, sh = s.motion.color, s.motion_shadow.shadow
      local near = {sh.shift[1] - 0.75, sh.shift[2] - 0.4}          -- come il gioco base: ombra piu vicina
      fall.pictures, fall.shadows = {}, {}
      for i, mode in ipairs({"forward", "backward"}) do
        fall.pictures[i] = M.anim(l, {run_mode = mode})
        fall.shadows[i] = M.anim(sh, {run_mode = mode, shift = near})
      end
    end
    local wreck = data.raw.corpse[name .. "-remnants"]
    if wreck then                                    -- ombra fusa sotto il corpo, come il relitto della capsula
      wreck.animation = {}
      for i = 1, 3 do
        local w = s["wreck" .. i]
        wreck.animation[i] = {layers = {still(w.shadow, {direction_count = 1, draw_as_shadow = false, tint = {0, 0, 0, 0.5}}),
                                        still(w.color, {direction_count = 1, tint = {0.72, 0.69, 0.66}})}}
      end
      wreck.icon, wreck.icon_size = s.icon.filename, s.icon.size
    end
  end)
end
robot("logistic-robot", {idle = "idle", in_motion = "motion", idle_with_cargo = "idle_cargo", in_motion_with_cargo = "motion_cargo"})
robot("construction-robot", {idle = "idle", in_motion = "motion", working = "working"})

---------------------------------------------------------------------------
-- Lotto 3: circuiti, casse logistiche, nastri, inseritori, assemblatori
---------------------------------------------------------------------------
-- Simboli accesi nell'oblo dei combinatori, uguali per tutti i versi.
local function symbols(e)
  local s = M.sprites("combinator-symbols")
  for key, part in pairs(s) do
    for _, field in pairs({key .. "_symbol_sprites", key .. "_sprites"}) do
      if e[field] and part.glow then
        local one = still(part.glow, {blend_mode = "normal"})
        e[field] = {north = one, east = one, south = one, west = one}
      end
    end
  end
end

local function leds(e, s)
  for _, d in pairs(DIRS) do
    e.sprites[d] = {layers = {still(s[d].color), still(s[d].shadow)}}
    e.activity_led_sprites[d] = still(s[d .. "_led"].glow)
  end
  for i in pairs(e.activity_led_light_offsets) do e.activity_led_light_offsets[i] = s[DIRS[i] .. "_led"].glow.shift end
end

for kind, name in pairs({["arithmetic-combinator"] = "arithmetic-combinator", ["decider-combinator"] = "decider-combinator",
                         ["selector-combinator"] = "selector-combinator"}) do
  entity(kind, name, function(e, s)
    leds(e, s); symbols(e)
    for i, d in pairs(DIRS) do
      e.input_connection_points[i], e.output_connection_points[i] = s.points[d].input, s.points[d].output
    end
  end)
end

entity("constant-combinator", "constant-combinator", function(e, s)
  leds(e, s)
  for i, d in pairs(DIRS) do e.circuit_wire_connection_points[i] = s.points[d].wire end
end)

local function wires(red, green)
  local function down(p) return {p[1] + 0.45, p[2] + 0.4} end
  return {wire = {red = red, green = green}, shadow = {red = down(red), green = down(green)}}
end

entity("power-switch", "power-switch", function(e, s)
  e.power_on_animation = M.body(s, "body", nil, 0.3)
  e.overlay_start, e.overlay_loop = EMPTY, EMPTY
  e.led_on, e.led_off = still(s.led_on.glow), still(s.led_off.glow)
  local function copper(p) return {wire = {copper = p}, shadow = {copper = {p[1] + 0.9, p[2] + 0.8}}} end
  e.left_wire_connection_point, e.right_wire_connection_point = copper(s.copper[1]), copper(s.copper[2])
  e.circuit_wire_connection_point = wires(s.circuit[1], s.circuit[2])
end)

entity("programmable-speaker", "programmable-speaker", function(e, s)
  e.sprite = {layers = {still(s.body.color), still(s.body.shadow)}}
end)

entity("display-panel", "display-panel", function(e, s)
  for i, d in pairs(DIRS) do
    e.sprites[d] = M.picture(s)
    e.circuit_connector[i] = {points = wires(s.circuit[1], s.circuit[2])}
  end
  e.icon_draw_specification = {shift = s.screen, scale = 0.5}
  e.text_shift = {0, s.screen[2] - 0.55}
end)

for _, name in pairs({"passive-provider-chest", "active-provider-chest", "storage-chest", "buffer-chest", "requester-chest"}) do
  entity("logistic-container", name, function(e, s)
    if e.robot_door then e.robot_door.animation = M.body(s, "body") else e.animation = M.body(s, "body") end
  end)
end

-- Nastri: foglio a 20 varianti; tunnel e smistatore usano il nastro del loro livello.
for _, tier in pairs({"", "fast-", "express-"}) do
  local found, b = pcall(M.sprites, tier .. "transport-belt")
  entity("transport-belt", tier .. "transport-belt", function(e, s)
    e.belt_animation_set.animation_set = s.belt
  end)
  entity("underground-belt", tier .. "underground-belt", function(e, s)
    local function row(i)
      return {sheets = {
        {filename = s.color.filename, priority = "extra-high", size = s.color.size, y = i * s.color.size, scale = s.color.scale},
        {filename = s.shadow.filename, priority = "extra-high", size = s.shadow.size, y = i * s.shadow.size, scale = s.shadow.scale, draw_as_shadow = true},
      }}
    end
    e.structure.direction_out, e.structure.direction_in = row(0), row(1)
    e.structure.direction_out_side_loading, e.structure.direction_in_side_loading = row(2), row(3)
    e.structure.back_patch, e.structure.front_patch = nil, nil
    if found then e.belt_animation_set.animation_set = b.belt end
  end)
  entity("splitter", tier .. "splitter", function(e, s)
    for _, d in pairs(DIRS) do
      e.structure[d] = M.body(s, d)
      if e.structure_patch then e.structure_patch[d] = EMPTY end
    end
    if found then e.belt_animation_set.animation_set = b.belt end
  end)
end

-- Inseritori: base a 4 versi; braccio e pinza li muove e li allunga il gioco.
for _, name in pairs({"burner-inserter", "inserter", "long-handed-inserter", "fast-inserter", "bulk-inserter"}) do
  entity("inserter", name, function(e, s)
    e.platform_picture = {sheets = {still(s.platform.color, {frames = 4}), still(s.platform.shadow, {frames = 4})}}
    for _, part in pairs({"hand_base", "hand_open", "hand_closed"}) do
      e[part .. "_picture"], e[part .. "_shadow"] = still(s[part].color), still(s[part].shadow)
    end
  end)
end

local ports_ok, ports = pcall(M.sprites, "assembler-ports")
for lv = 1, 3 do
  entity("assembling-machine", "assembling-machine-" .. lv, function(e, s)
    local glow = {fadeout = true, animation = still(s.body.glow)}
    e.graphics_set = {animation = M.body(s, "body", nil, 0.25), working_visualisations = {glow}}
    for _, fb in pairs(e.fluid_boxes or {}) do
      if type(fb) == "table" and ports_ok then
        fb.pipe_picture = {}
        for _, d in pairs(DIRS) do fb.pipe_picture[d] = M.picture(ports, d) end
      end
    end
  end)
end

---------------------------------------------------------------------------
-- Lotto 4: monorotaia, segnali, fermata, treni
---------------------------------------------------------------------------
-- Binari: traverse (con l'ombra), anima, ala, fili arancio e guida nei cinque strati del gioco, cosi
-- negli scambi e negli incroci i rami si fondono qualunque sia l'ordine di disegno.
local ends_ok, rail = pcall(M.sprites, "rail")
local OPPOSITE = {south = "north", southwest = "northeast", west = "east", northwest = "southeast"}
for _, name in pairs({"straight-rail", "half-diagonal-rail", "curved-rail-a", "curved-rail-b"}) do
  entity(name, name, function(e, s)
    local function one(l, extra)
      if not l then return nil end
      return {still(l, extra)}
    end
    for _, d in pairs({"north", "northeast", "east", "southeast", "south", "southwest", "west", "northwest"}) do
      local k = s[d .. "_guide"] and d or OPPOSITE[d]
      local p = e.pictures[d]
      p.water_reflection = nil
      p.stone_path_background, p.stone_path = one(s[k .. "_ties"].color), one(s[k .. "_web"].color)
      p.ties, p.backplates, p.metals = one(s[k .. "_flange"].color), one(s[k .. "_lines"].color), one(s[k .. "_guide"].color)
    end
    if ends_ok then
      local function sheet(l) return still(l, {}) end
      e.pictures.rail_endings = {sheets = {sheet(rail["end"].color), sheet(rail["end"].shadow)}}
    end
  end)
end
if ends_ok then M.icon("rail", "straight-rail", rail.icon) end

for _, name in pairs({"rail-signal", "rail-chain-signal"}) do
  entity(name, name, function(e, s)
    local n = s.body.color.line_length
    local function layer(l, extra)
      local o = still(l, extra)
      o.frame_count, o.line_length, o.direction_count = n, n, 16
      return o
    end
    for _, key in pairs({"ground_picture_set", "elevated_picture_set"}) do
      local g = e[key]
      if g then
        g.structure = {layers = {layer(s.body.color), layer(s.body.shadow),
          layer(s.body.glow, {draw_as_glow = false, draw_as_light = true})}}
        g.structure_render_layer = "object"
      end
    end
    e.ground_picture_set.rail_piece = nil          -- la freccia sulla piastra indica il verso
  end)
end

entity("train-stop", "train-stop", function(e, s)
  local one, two = {}, {}
  for _, d in pairs(DIRS) do
    e.rail_overlay_animations[d] = still(s[d .. "_rail"].color)
    e.animations[d] = {layers = {still(s[d].color), still(s[d].shadow)}}
    e.top_animations[d] = {layers = {still(s[d .. "_top"].color),
      still(s[d .. "_mask"].color, {apply_runtime_tint = true, tint_as_overlay = true, flags = {"mask"}})}}
    for k = 1, 2 do
      e["light" .. k].picture[d], e["light" .. k].red_picture[d] = still(s[d .. "_on" .. k].glow), still(s[d .. "_red" .. k].glow)
    end
  end
end)

-- Treni: cassa, maschera del colore scelto dal giocatore, ombra; i carrelli stanno sulla trave.
local wheels_ok, wheels = pcall(M.sprites, "train-wheels")
local ORANGE = {r = 0.86, g = 0.36, b = 0.1, a = 1}
local function train(e, s, n, tinted)
  local opt = n == 128 and {back_equals_front = true} or {}
  local layers = {M.rotated(s.body.color, opt)}
  if tinted then
    layers[2] = M.rotated(s.mask.color, copy(opt, {apply_runtime_tint = true, tint_as_overlay = true, flags = {"mask"}}))
    e.color = ORANGE
  end
  layers[#layers + 1] = M.rotated(s.body.shadow, opt)
  e.pictures = {rotated = {layers = layers}}
  if wheels_ok then e.wheels = {rotated = M.rotated(wheels.body.color, {back_equals_front = true})} end
end

entity("locomotive", "locomotive", function(e, s)
  train(e, s, 256, true)
  e.front_light_pictures = {rotated = {layers = {M.rotated(s.light.glow, {draw_as_glow = false, draw_as_light = true})}}}
end)

entity("cargo-wagon", "cargo-wagon", function(e, s)
  train(e, s, 128, true)
  for _, d in pairs({"horizontal", "vertical"}) do
    e[d .. "_doors"] = {layers = {M.anim(s[d].color),
      M.anim(s[d .. "_mask"].color, {apply_runtime_tint = true, tint_as_overlay = true, flags = {"mask"}})}}
  end
end)

entity("fluid-wagon", "fluid-wagon", function(e, s) train(e, s, 128, false) end)

return M
