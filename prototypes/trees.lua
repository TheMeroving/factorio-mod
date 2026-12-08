-- Alberi (proposte G e H): fogli di tools/blender/trees.py. Ogni tipo del gioco cresce in una fascia di umidita' e
-- temperatura, che non si tocca: le specie tropicali prendono i tipi delle zone umide, quelle del deserto i tipi secchi.
local DIR = "__industrial-reskin__/graphics/trees/"
local SPECIES = {
  ["tree-01"] = "bamboo", ["tree-04"] = "banana", ["tree-05"] = "coconut-palm",                    -- bagnato
  ["tree-02"] = "fan-palm", ["tree-07"] = "areca-palm", ["tree-03"] = "date-palm",                 -- umido
  ["tree-02-red"] = "agave", ["tree-08"] = "joshua-tree", ["tree-09"] = "prickly-pear",            -- medio
  ["tree-06"] = "ocotillo", ["tree-08-brown"] = "euphorbia", ["tree-09-brown"] = "saguaro",        -- secco
  ["tree-06-brown"] = "agave", ["tree-08-red"] = "saguaro", ["tree-09-red"] = "prickly-pear",      -- molto secco
}
local DEAD = {
  ["dry-tree"] = "dry-shrub", ["dead-tree-desert"] = "saguaro-skeleton", ["dead-grey-trunk"] = "broken-palm",
  ["dead-dry-hairy-tree"] = "fallen-palm", ["dry-hairy-tree"] = "dead-palm",
}
local ROWS = 8
-- Il colore e' gia' negli sprite: le tinte cambiano solo un poco da una pianta all'altra.
local COLORS = {{255, 255, 255}, {255, 250, 225}, {235, 255, 235}, {255, 240, 205}, {225, 240, 225}, {250, 255, 215}, {240, 235, 225}, {230, 250, 245}}

local cache = {}
local function cells(species)
  cache[species] = cache[species] or require("graphics/trees/" .. species)
  return cache[species]
end

local function sheet(species, part, row, more)
  local c = cells(species)[part]
  local s = {filename = DIR .. species .. "-" .. part .. ".png", width = c.width, height = c.height, y = row * c.height,
             frame_count = c.frames, line_length = c.frames, shift = c.shift, scale = 0.5}
  for k, v in pairs(more or {}) do s[k] = v end
  return s
end

local function icon(e, species)
  e.icon, e.icon_size, e.icons = "__industrial-reskin__/graphics/icons/" .. species .. ".png", 64, nil
end

for name, species in pairs(SPECIES) do
  local t = data.raw.tree[name]
  if t and t.variations then
    local cactus = cells(species).trunk.frames > 1
    for i, v in pairs(t.variations) do
      local row = (i - 1) % ROWS
      v.trunk = sheet(species, "trunk", row, {flags = {"mipmap"}})
      v.leaves = sheet(species, "leaves", row, {flags = {"mipmap"}})
      v.normal = cells(species).normal and sheet(species, "normal", row) or nil
      v.shadow = sheet(species, "shadow", row, {flags = {"mipmap", "shadow"}, draw_as_shadow = true})
      v.disable_shadow_distortion_beginning_at_frame = cactus and 0 or 2
      v.overlay = nil
      if cactus then                                   -- un cactus non perde foglie quando lo si taglia
        v.leaves_when_damaged, v.leaves_when_destroyed, v.leaves_when_mined_manually, v.leaves_when_mined_automatically = 0, 0, 0, 0
      end
    end
    t.variation_weights = nil
    t.colors = COLORS
    icon(t, species)
    -- Ceppo: quello del tipo, o uno nuovo dove il gioco ne usa uno solo per specie che qui sono diverse.
    local old = data.raw.corpse[t.corpse]
    if old then
      local stump = old
      if t.corpse ~= name .. "-stump" then
        stump = table.deepcopy(old); stump.name = "industrial-reskin-" .. name .. "-stump"
        t.corpse, t.remains_when_mined = stump.name, stump.name
        data:extend({stump})
      end
      stump.animation = {}
      for row = 0, ROWS - 1 do stump.animation[row + 1] = sheet(species, "stump", row, {frame_count = 1, direction_count = 1}) end
    end
  end
end

for name, species in pairs(DEAD) do
  local t = data.raw.tree[name]
  if t and t.pictures then
    local n = #t.pictures
    t.pictures = {}
    for i = 1, n do
      local row = (i - 1) % ROWS
      t.pictures[i] = {layers = {sheet(species, "shadow", row, {draw_as_shadow = true}), sheet(species, "trunk", row)}}
      for _, l in pairs(t.pictures[i].layers) do l.frame_count, l.line_length = nil, nil end
    end
    icon(t, species)
  end
end
