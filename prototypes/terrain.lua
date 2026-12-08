-- Terreno naturale (proposta A, docs/brief.md): texture continue di 16 x 16 tile generate da
-- tools/blender/terrain.py, acqua meno accesa, decorazioni vanilla intonate con `tint`, rocce di tools/blender/rocks.py.
-- Solo immagini e colori: generazione della mappa, velocita e collisioni restano quelle del gioco.

local COLORS = require("graphics/terrain/colors")

-- Le maschere dei bordi sono quelle del gioco, per riferimento.
local edge = table.deepcopy(data.raw.tile["landfill"].variants.transition)

for name, c in pairs(COLORS) do
  local t = data.raw.tile[name]
  if t then
    t.variants = {
      transition = table.deepcopy(edge),
      material_texture_width_in_tiles = 16, material_texture_height_in_tiles = 16,
      material_background = {picture = "__industrial-reskin__/graphics/terrain/" .. name .. ".png", count = 1, scale = 0.5},
    }
    t.map_color = {c[1] * 0.8, c[2] * 0.8, c[3] * 0.8}
  end
end

for name, w in pairs({water = {{44, 92, 104}, {36, 52, 36}}, deepwater = {{35, 74, 83}, {29, 42, 29}}}) do
  local t = data.raw.tile[name]
  if t then t.effect_color, t.effect_color_secondary = w[1], w[2] end
end

-- tint moltiplica il colore dello sprite: abbassando rosso e verde si toglie l'arancione.
local function tint(o, c)
  if type(o) ~= "table" then return end
  if (o.filename or o.filenames) and not o.draw_as_shadow and not o.draw_as_light then o.tint = c end
  for k, v in pairs(o) do if k ~= "tint" then tint(v, c) end end
end

local SAND, MUD, EARTH = {0.50, 0.65, 1}, {0.62, 0.78, 1}, {0.74, 0.90, 1}
local DECORATIVES = {
  ["sand-decal"] = SAND, ["sand-dune-decal"] = SAND, ["light-mud-decal"] = {0.58, 0.69, 1},
  ["red-desert-decal"] = {0.70, 0.78, 1}, ["dark-mud-decal"] = MUD, ["cracked-mud-decal"] = MUD,
  ["brown-hairy-grass"] = {0.80, 1, 1}, ["brown-carpet-grass"] = {0.80, 0.95, 1}, ["brown-fluff"] = EARTH, ["brown-fluff-dry"] = EARTH,
  ["brown-asterisk"] = {0.85, 0.95, 1}, ["red-asterisk"] = {0.80, 0.95, 1}, ["red-croton"] = {0.80, 0.95, 1}, ["red-pita"] = {0.78, 1, 1},
  ["red-desert-bush"] = {0.80, 0.95, 1}, ["garballo-mini-dry"] = {0.85, 0.95, 1},
}
for name, c in pairs(DECORATIVES) do
  local d = data.raw["optimized-decorative"][name]
  if d then tint(d.pictures, c) end
end

-- Rocce (proposta A): fogli di tools/blender/rocks.py, stesse varianti e misure del gioco.
for name, s in pairs(require("graphics/rocks/sheets")) do
  local big = data.raw["simple-entity"][name]
  local e = big or data.raw["optimized-decorative"][name]
  if e then
    local function sprite(i, suffix, shadow)
      return {filename = "__industrial-reskin__/graphics/rocks/" .. name .. suffix .. ".png", width = s.width, height = s.height,
              x = (i % s.columns) * s.width, y = math.floor(i / s.columns) * s.height, shift = s.shift, scale = 0.5, draw_as_shadow = shadow}
    end
    e.pictures = {}
    for i = 0, s.n - 1 do
      e.pictures[i + 1] = s.shadow and {layers = {sprite(i, "-shadow", true), sprite(i, "")}} or sprite(i, "")
    end
    if big then
      e.icon, e.icon_size, e.icons = "__industrial-reskin__/graphics/icons/" .. name .. ".png", 64, nil
      e.map_color = name == "big-sand-rock" and {107, 91, 69} or {86, 81, 74}
    end
  end
end

-- Giacimenti (proposta F): fogli di tools/blender/ores.py, 16 varianti per 8 stadi. Le lastre combaciano fra una
-- casella e l'altra, quindi niente spostamento casuale dello sprite.
for _, name in pairs({"iron-ore", "copper-ore", "coal", "stone", "uranium-ore"}) do
  local r = data.raw.resource[name]
  if r then
    local function sheet(suffix, more)
      local s = {filename = "__industrial-reskin__/graphics/ores/" .. name .. suffix .. ".png", priority = "extra-high", size = 128,
                 frame_count = 16, variation_count = 8, scale = 0.5}
      for k, v in pairs(more or {}) do s[k] = v end
      return {sheet = s}
    end
    r.stages = sheet("")
    r.randomize_visual_position = false
    if r.stages_effect then r.stages_effect = sheet("-glow", {blend_mode = "additive", flags = {"light"}}) end
  end
end
local oil = data.raw.resource["crude-oil"]
if oil then
  oil.stages = {sheet = {filename = "__industrial-reskin__/graphics/ores/crude-oil.png", priority = "extra-high", width = 256, height = 192,
                         frame_count = 4, variation_count = 1, scale = 0.5}}
end
