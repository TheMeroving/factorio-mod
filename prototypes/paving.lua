-- Pavimentazioni (proposta B, docs/brief.md): texture continue di 16 x 16 tile, cordoli e muri verso
-- l'acqua generati da tools/blender/paving.py. Solo immagini: velocita e collisioni restano del gioco.

local G = "__industrial-reskin__/graphics/terrain/paving/"
local PARTS = {inner_corner = "inner-corner", outer_corner = "outer-corner", side = "side", u_transition = "u", o_transition = "o"}

local function layout(kind, suffix)
  local o = {}
  for k, part in pairs(PARTS) do o[k] = {spritesheet = G .. kind .. "-" .. part .. suffix .. ".png", count = 1, scale = 0.5} end
  return o
end

-- Mappa degli effetti dell'acqua (schiuma attorno ai muri): foglio del gioco, per riferimento. Le
-- posizioni delle parti stavano nel `layout` che togliamo, quindi vanno riportate qui.
local function effect_map(tr)
  local sheet, l = tr.effect_map_layout and tr.effect_map_layout.spritesheet, tr.layout
  if not (sheet and l) then return end
  local o = {}
  for k in pairs(PARTS) do
    o[k] = {spritesheet = sheet, count = 1, scale = l.scale or 0.5, y = l[k .. "_y"] or 0, tile_height = l[k .. "_tile_height"] or 1}
  end
  tr.effect_map_layout = o
end

local function surface(t, file)
  t.variants.main = nil
  t.variants.material_background = {picture = G .. file .. ".png", count = 1, scale = 0.5}
  t.variants.material_texture_width_in_tiles = 16
  t.variants.material_texture_height_in_tiles = 16
end

local function paving(t, kind)
  surface(t, kind)
  t.variants.transition = {overlay_layout = layout(kind, ""), mask_layout = layout(kind, "-mask")}
  -- Verso l'acqua e il bordo della mappa: stesso cordolo, con il muro sotto. Restano le tile a cui
  -- si applicano e i livelli.
  for _, list in pairs({t.transitions or {}, t.transitions_between_transitions or {}}) do
    for _, tr in pairs(list) do
      effect_map(tr)
      tr.spritesheet, tr.layout = nil, nil
      tr.overlay_layout, tr.mask_layout = layout(kind, ""), layout(kind, "-mask")
      tr.background_layout, tr.background_enabled = layout(kind, "-wall"), true
    end
  end
end

for name, t in pairs(data.raw.tile) do
  if name == "stone-path" or name == "concrete" then paving(t, name)
  elseif name == "refined-concrete" or name:find("%-refined%-concrete$") then paving(t, "refined-concrete")   -- i colorati usano `tint`
  end
end
for _, hazard in pairs({"hazard-concrete", "refined-hazard-concrete"}) do
  for _, side in pairs({"left", "right"}) do
    local t = data.raw.tile[hazard .. "-" .. side]
    if t then surface(t, hazard .. "-" .. side) end
  end
end

-- Icone: cementi da paving.py, mattone e discarica da tools/blender/item_icons.py.
for _, name in pairs({"stone-brick", "landfill", "concrete", "hazard-concrete", "refined-concrete", "refined-hazard-concrete"}) do
  local item = data.raw.item[name]
  if item then item.icon, item.icon_size, item.icons = "__industrial-reskin__/graphics/icons/" .. name .. ".png", 64, nil end
end
