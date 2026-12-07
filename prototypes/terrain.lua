-- Terreno naturale (proposta A, docs/brief.md): texture continue di 16 x 16 tile generate da
-- tools/blender/terrain.py, acqua meno accesa, decorazioni e rocce vanilla intonate con `tint`.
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

local SAND, MUD, EARTH, ROCK = {0.50, 0.65, 1}, {0.62, 0.78, 1}, {0.74, 0.90, 1}, {0.84, 0.94, 1}
local DECORATIVES = {
  ["sand-decal"] = SAND, ["sand-dune-decal"] = SAND, ["light-mud-decal"] = {0.58, 0.69, 1},
  ["red-desert-decal"] = {0.70, 0.78, 1}, ["dark-mud-decal"] = MUD, ["cracked-mud-decal"] = MUD,
  ["medium-rock"] = ROCK, ["small-rock"] = ROCK, ["tiny-rock"] = ROCK, ["medium-sand-rock"] = ROCK, ["small-sand-rock"] = ROCK,
  ["brown-hairy-grass"] = {0.80, 1, 1}, ["brown-carpet-grass"] = {0.80, 0.95, 1}, ["brown-fluff"] = EARTH, ["brown-fluff-dry"] = EARTH,
  ["brown-asterisk"] = {0.85, 0.95, 1}, ["red-asterisk"] = {0.80, 0.95, 1}, ["red-croton"] = {0.80, 0.95, 1}, ["red-pita"] = {0.78, 1, 1},
  ["red-desert-bush"] = {0.80, 0.95, 1}, ["garballo-mini-dry"] = {0.85, 0.95, 1},
}
for name, c in pairs(DECORATIVES) do
  local d = data.raw["optimized-decorative"][name]
  if d then tint(d.pictures, c) end
end
for _, name in pairs({"huge-rock", "big-rock", "big-sand-rock"}) do
  local e = data.raw["simple-entity"][name]
  if e then tint(e.pictures or e.picture, ROCK) end
end
