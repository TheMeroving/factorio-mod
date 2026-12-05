-- Override grafici delle entita vanilla e rimozione di nemici e oggetti militari.

local log_prefix = "[industrial-reskin] "

---------------------------------------------------------------------------
-- 1. Niente nemici: nidi e vermi non vengono piu generati sulla mappa.
---------------------------------------------------------------------------
for _, type_name in pairs({"unit-spawner", "turret"}) do
  for name, proto in pairs(data.raw[type_name] or {}) do
    if proto.autoplace then
      proto.autoplace = nil
      log(log_prefix .. "autoplace rimosso: " .. type_name .. "/" .. name)
    end
  end
end

---------------------------------------------------------------------------
-- 2. Oggetti militari: armi, munizioni, capsule da combattimento, torrette,
--    muri, cancelli, mine, artiglieria, robot da combattimento.
---------------------------------------------------------------------------
local military_entity_types = {
  ["ammo-turret"] = true, ["electric-turret"] = true, ["fluid-turret"] = true,
  ["artillery-turret"] = true, ["artillery-wagon"] = true, ["wall"] = true,
  ["gate"] = true, ["land-mine"] = true,
}

local military_capsules = {
  ["grenade"] = true, ["cluster-grenade"] = true, ["poison-capsule"] = true,
  ["slowdown-capsule"] = true, ["defender-capsule"] = true,
  ["distractor-capsule"] = true, ["destroyer-capsule"] = true,
  ["discharge-defense-remote"] = true, ["artillery-targeting-remote"] = true,
}

local function entity_type_of(name)
  for type_name in pairs(military_entity_types) do
    if data.raw[type_name] and data.raw[type_name][name] then return type_name end
  end
  return nil
end

local military_items = {}
for name in pairs(data.raw["gun"] or {}) do military_items[name] = true end
for name in pairs(data.raw["ammo"] or {}) do military_items[name] = true end
for name in pairs(military_capsules) do
  if data.raw["capsule"] and data.raw["capsule"][name] then military_items[name] = true end
end
-- Gli oggetti sono i prototipi con stack_size, qualunque sia il loro tipo.
for _, protos in pairs(data.raw) do
  for name, proto in pairs(protos) do
    if proto.stack_size then
      if proto.place_result and entity_type_of(proto.place_result) then
        military_items[name] = true
      end
      if name == "military-science-pack" then military_items[name] = true end
    end
  end
end

local function recipe_results(recipe)
  local names = {}
  for _, r in pairs(recipe.results or {}) do
    if r.name then names[#names + 1] = r.name end
  end
  return names
end

local function is_military_recipe(recipe)
  for _, name in pairs(recipe_results(recipe)) do
    if military_items[name] then return true end
  end
  return false
end

-- Un oggetto militare che serve da ingrediente a una ricetta civile resta
-- disponibile (es. la granata per gli esplosivi da scogliera). Si ripete
-- finche l'insieme non cambia, perche liberare un oggetto puo liberarne altri.
local changed = true
while changed do
  changed = false
  for _, recipe in pairs(data.raw["recipe"]) do
    if not is_military_recipe(recipe) then
      for _, ing in pairs(recipe.ingredients or {}) do
        if ing.name and military_items[ing.name] then
          military_items[ing.name] = nil
          changed = true
          log(log_prefix .. "tenuto perche ingrediente di " .. recipe.name .. ": " .. ing.name)
        end
      end
    end
  end
end

-- Ricette militari: disattivate e nascoste.
local military_recipes = {}
for name, recipe in pairs(data.raw["recipe"]) do
  if is_military_recipe(recipe) then
    military_recipes[name] = true
    recipe.enabled = false
    recipe.hidden = true
  end
end

-- Oggetti militari nascosti dai menu e dai filtri.
for type_name, items in pairs(data.raw) do
  for name in pairs(military_items) do
    local item = items[name]
    if item and (item.stack_size ~= nil) then item.hidden = true end
  end
end

---------------------------------------------------------------------------
-- 3. Ricerche: tolte le ricompense militari, nascoste le ricerche rimaste
--    vuote, e tolta la fiala militare dai costi.
---------------------------------------------------------------------------
local military_modifiers = {
  ["turret-attack"] = true, ["ammo-damage"] = true, ["gun-speed"] = true,
  ["maximum-following-robots-count"] = true, ["artillery-range"] = true,
}

local techs = data.raw["technology"]
local hidden_techs = {}

for name, tech in pairs(techs) do
  if tech.effects and #tech.effects > 0 then
    local kept, removed = {}, 0
    for _, effect in pairs(tech.effects) do
      local military = (effect.type == "unlock-recipe" and military_recipes[effect.recipe])
        or military_modifiers[effect.type]
      if military then removed = removed + 1 else kept[#kept + 1] = effect end
    end
    if removed > 0 then
      tech.effects = kept
      if #kept == 0 then hidden_techs[name] = true end
    end
  end
  if tech.unit and tech.unit.ingredients then
    local kept = {}
    for _, ing in pairs(tech.unit.ingredients) do
      local ing_name = ing.name or ing[1]
      if ing_name ~= "military-science-pack" then kept[#kept + 1] = ing end
    end
    tech.unit.ingredients = kept
  end
end

-- Le ricerche nascoste vengono tolte dai prerequisiti delle altre, e
-- sostituite con i loro stessi prerequisiti, cosi l'albero resta collegato.
local function visible_prereqs(name, out, seen)
  if seen[name] then return end
  seen[name] = true
  if not hidden_techs[name] then out[name] = true; return end
  for _, p in pairs(techs[name].prerequisites or {}) do visible_prereqs(p, out, seen) end
end

for name, tech in pairs(techs) do
  if tech.prerequisites then
    local set, seen = {}, {}
    for _, p in pairs(tech.prerequisites) do visible_prereqs(p, set, seen) end
    local list = {}
    for p in pairs(set) do list[#list + 1] = p end
    table.sort(list)
    tech.prerequisites = list
  end
end

for name in pairs(hidden_techs) do
  techs[name].hidden = true
  techs[name].enabled = false
  log(log_prefix .. "ricerca nascosta: " .. name)
end

---------------------------------------------------------------------------
-- 4. Grafica delle entita: sprite generati da tools/ (vedi docs/brief.md).
--    Ogni entita ha graphics/entity/<nome>/sprites.lua con i layer color,
--    shadow e glow; qui si sostituiscono solo le immagini, non il gameplay.
---------------------------------------------------------------------------
local function sprites(name)
  return require("graphics/entity/" .. name .. "/sprites")
end

do
  local s = sprites("assembling-machine-1")
  local am = data.raw["assembling-machine"]["assembling-machine-1"]
  -- Stesso ritmo del vanilla (64 frame a velocita 1): un ciclo ogni 128 tick alla
  -- velocita della macchina 1, qualunque sia il numero di frame generati.
  local speed = s.color.frame_count / 64
  s.color.animation_speed = speed
  s.shadow.animation_speed = speed
  am.graphics_set.animation = {layers = {s.color, s.shadow}}
  am.graphics_set.working_visualisations = {
    {fadeout = true, animation = s.glow},
  }
  log(log_prefix .. "grafica nuova: assembling-machine-1")
end

do
  local s = sprites("stone-furnace")
  local furnace = data.raw["furnace"]["stone-furnace"]
  -- Corpo statico; fiamma (16 frame) e luce sul terreno solo mentre lavora,
  -- con il tremolio del vanilla.
  s.glow.animation_speed = 0.5
  furnace.graphics_set.animation = {layers = {s.color, s.shadow}}
  furnace.graphics_set.working_visualisations = {
    {fadeout = true, effect = "flicker", animation = s.glow},
    {fadeout = true, effect = "flicker", animation = s.light},
  }
  -- Il fumo esce dalla bocca del nostro camino (nord-est): x = 0,42; y sullo schermo
  -- = -(0,38 * sin45 + (1,85 - 0,5) * cos45) = -1,22 con la centratura a meta corpo.
  for _, smoke in pairs(furnace.energy_source.smoke or {}) do
    smoke.position = {0.42, -1.22}
  end
  log(log_prefix .. "grafica nuova: stone-furnace")
end

do
  local s = sprites("inserter")
  local ins = data.raw["inserter"]["inserter"]
  -- I pezzi dell'inserter sono Sprite semplici, non animazioni: si tengono solo i
  -- campi validi. La base e un foglio a 4 direzioni (nord, est, sud, ovest).
  local function sprite(l, extra)
    local out = {filename = l.filename, priority = l.priority, width = l.width,
                 height = l.height, shift = l.shift, scale = l.scale,
                 draw_as_shadow = l.draw_as_shadow}
    for k, v in pairs(extra or {}) do out[k] = v end
    return out
  end
  ins.platform_picture = {sheets = {
    sprite(s.platform.color, {frames = 4}),
    sprite(s.platform.shadow, {frames = 4}),
  }}
  ins.hand_base_picture = sprite(s.hand_base.color)
  ins.hand_open_picture = sprite(s.hand_open.color)
  ins.hand_closed_picture = sprite(s.hand_closed.color)
  ins.hand_base_shadow = sprite(s.hand_base.shadow)
  ins.hand_open_shadow = sprite(s.hand_open.shadow)
  ins.hand_closed_shadow = sprite(s.hand_closed.shadow)
  log(log_prefix .. "grafica nuova: inserter")
end

do
  local s = sprites("transport-belt")
  local belt = data.raw["transport-belt"]["transport-belt"]
  -- Solo il foglio del nastro (20 varianti x 16 frame); il lettore di circuito resta
  -- vanilla. Nastri sotterranei e splitter hanno un loro set e restano vanilla.
  belt.belt_animation_set.animation_set = s.belt
  log(log_prefix .. "grafica nuova: transport-belt")
end

do
  -- Nastro sotterraneo: il nastro e gia il nostro (stesso set di animazione del
  -- transport-belt); qui il cofano del tunnel. Righe del foglio: uscita, ingresso,
  -- uscita e ingresso con carico laterale; colonne N, E, S, O.
  local s = sprites("underground-belt")
  local ug = data.raw["underground-belt"]["underground-belt"]
  local function row(i)
    return {sheets = {
      {filename = s.color.filename, priority = "extra-high", width = s.color.size,
       height = s.color.size, y = i * s.color.size, scale = s.color.scale},
      {filename = s.shadow.filename, priority = "extra-high", width = s.shadow.size,
       height = s.shadow.size, y = i * s.shadow.size, scale = s.shadow.scale, draw_as_shadow = true},
    }}
  end
  ug.structure.direction_out = row(0)
  ug.structure.direction_in = row(1)
  ug.structure.direction_out_side_loading = row(2)
  ug.structure.direction_in_side_loading = row(3)
  ug.structure.back_patch = nil
  ug.structure.front_patch = nil
  log(log_prefix .. "grafica nuova: underground-belt")
end

do
  -- Splitter: il nastro e gia il nostro; qui la struttura animata (32 frame per
  -- direzione, rulli che girano col nastro) con l'ombra statica ripetuta.
  local s = sprites("splitter")
  local sp = data.raw["splitter"]["splitter"]
  local empty = {filename = "__core__/graphics/empty.png", priority = "extra-high", width = 1, height = 1}
  for _, dir in pairs({"north", "east", "south", "west"}) do
    sp.structure[dir] = {layers = {s[dir].color, s[dir].shadow}}
    sp.structure_patch[dir] = empty
  end
  log(log_prefix .. "grafica nuova: splitter")
end

do
  -- Trivella elettrica: un'animazione per direzione (corona che gira, 32 frame) con
  -- l'ombra statica ripetuta. Il grafico vanilla e fatto di molte visualizzazioni (testa
  -- che sale e scende, uscita, polvere): si sostituisce tutto il set, anche quello "wet"
  -- (con fluido in ingresso), e si toglie la toppa a terra (integration_patch).
  local s = sprites("electric-mining-drill")
  local drill = data.raw["mining-drill"]["electric-mining-drill"]
  local anim = {}
  for _, dir in pairs({"north", "east", "south", "west"}) do
    anim[dir] = {layers = {s[dir].color, s[dir].shadow}}
  end
  drill.graphics_set = {animation = anim, animation_progress = 1}
  drill.wet_mining_graphics_set = {animation = anim, animation_progress = 1}
  drill.integration_patch = nil
  log(log_prefix .. "grafica nuova: electric-mining-drill")
end

do
  -- Trivella a combustibile: come l'elettrica, piu il set specchiato (il gioco puo
  -- specchiarla) e il fumo spostato sul camino (punti dal modello, una per direzione).
  local s = sprites("burner-mining-drill")
  local drill = data.raw["mining-drill"]["burner-mining-drill"]
  local anim, flipped = {}, {}
  for _, dir in pairs({"north", "east", "south", "west"}) do
    anim[dir] = {layers = {s[dir].color, s[dir].shadow}}
    flipped[dir] = {layers = {s[dir .. "_flipped"].color, s[dir .. "_flipped"].shadow}}
  end
  drill.graphics_set = {animation = anim, animation_progress = 1}
  drill.graphics_set_flipped = {animation = flipped, animation_progress = 1}
  for _, smoke in pairs(drill.energy_source.smoke or {}) do
    smoke.position = nil
    for _, dir in pairs({"north", "east", "south", "west"}) do
      smoke[dir .. "_position"] = s.smoke[dir]
    end
  end
  log(log_prefix .. "grafica nuova: burner-mining-drill")
end

do
  -- Pompa d'acqua: una sola animazione per direzione (ventola che gira) con l'ombra;
  -- tolti gambe, parte sott'acqua, vetro e fluido del vanilla.
  local s = sprites("offshore-pump")
  local pump = data.raw["offshore-pump"]["offshore-pump"]
  local anim = {}
  for _, dir in pairs({"north", "east", "south", "west"}) do
    anim[dir] = {layers = {s[dir].color, s[dir].shadow}}
  end
  pump.graphics_set = {animation = anim}
  log(log_prefix .. "grafica nuova: offshore-pump")
end

do
  -- Caldaia: struttura statica (colore e ombra) e fuoco nella bocca del focolare come
  -- layer glow che il gioco accende mentre brucia; fumo spostato sul camino. Verso sud
  -- la bocca e girata dall'altra parte: niente fuoco visibile.
  local s = sprites("boiler")
  local boiler = data.raw["boiler"]["boiler"]
  for _, dir in pairs({"north", "east", "south", "west"}) do
    local light = table.deepcopy(s.light)
    light.shift = s.fire_light[dir]
    boiler.pictures[dir] = {
      structure = {layers = {s[dir].color, s[dir].shadow}},
      fire = s[dir].glow,
      -- luce calda sul terreno attorno al focolare mentre brucia
      fire_glow = light,
    }
  end
  for _, smoke in pairs(boiler.energy_source.smoke or {}) do
    for _, dir in pairs({"north", "east", "south", "west"}) do
      smoke[dir .. "_position"] = s.smoke[dir]
    end
  end
  log(log_prefix .. "grafica nuova: boiler")
end

do
  -- Motore a vapore: due orientamenti come il vanilla (nord verticale, est orizzontale),
  -- 32 frame (albero, biella, testa a croce e volano) con l'ombra statica ripetuta.
  local s = sprites("steam-engine")
  local engine = data.raw["generator"]["steam-engine"]
  for _, dir in pairs({"north", "east"}) do
    engine.pictures[dir] = {animation = {layers = {s[dir].color, s[dir].shadow}}}
  end
  log(log_prefix .. "grafica nuova: steam-engine")
end

do
  -- Tubi: una riga del foglio per variante di giunzione (nomi delle righe in grid_rows,
  -- uguali alle chiavi di pipe.pictures). Visualizzazioni, flusso e fondo del fluido
  -- restano del gioco; l'oblo della finestra e nostro e il fluido si disegna li sopra.
  -- shift: l'asse del tubo cade sul centro della casella, come nel gioco base (vedi
  -- SCREEN_LIFT in tools/blender/pipe_common.py)
  local function grid_sprite(s, i)
    return {layers = {
      {filename = s.color.filename, priority = "extra-high", width = s.color.size, height = s.color.size,
       y = i * s.color.size, scale = s.color.scale, shift = s.shift},
      {filename = s.shadow.filename, priority = "extra-high", width = s.shadow.size, height = s.shadow.size,
       y = i * s.shadow.size, scale = s.shadow.scale, shift = s.shift, draw_as_shadow = true},
    }}
  end
  local s = sprites("pipe")
  local pipe = data.raw["pipe"]["pipe"]
  for i, key in pairs(s.grid_rows) do
    if key:find("_background", 1, true) then
      -- fondo dell'oblo (sotto il fluido): solo colore
      pipe.pictures[key] = grid_sprite(s, i - 1).layers[1]
    else
      pipe.pictures[key] = grid_sprite(s, i - 1)
    end
  end
  pipe.horizontal_window_bounding_box = s.window
  pipe.vertical_window_bounding_box = s.window
  log(log_prefix .. "grafica nuova: pipe")

  local g = sprites("pipe-to-ground")
  local ptg = data.raw["pipe-to-ground"]["pipe-to-ground"]
  for i, key in pairs(g.grid_rows) do ptg.pictures[key] = grid_sprite(g, i - 1) end
  log(log_prefix .. "grafica nuova: pipe-to-ground")

  -- Coperture dei collegamenti liberi: sostituite in ogni fluid box che usa quelle del
  -- gioco base (caldaia, pompe, motori, assemblatori, serbatoi, ...). Quelle di altri mod
  -- restano.
  local c = sprites("pipe-covers")
  local covers = {}
  for i, key in pairs(c.grid_rows) do covers[key] = grid_sprite(c, i - 1) end
  local function is_vanilla(pc)
    local ok = false
    local function scan(t)
      if type(t) ~= "table" then return end
      if type(t.filename) == "string" and t.filename:find("__base__/graphics/entity/pipe-covers/", 1, true) then
        ok = true
      end
      for _, v in pairs(t) do scan(v) end
    end
    scan(pc)
    return ok
  end
  local replaced = 0
  local function walk(t, seen)
    if type(t) ~= "table" or seen[t] then return end
    seen[t] = true
    for k, v in pairs(t) do
      if k == "pipe_covers" and type(v) == "table" and is_vanilla(v) then
        t[k] = covers
        replaced = replaced + 1
      else
        walk(v, seen)
      end
    end
  end
  for _, type_name in pairs({"assembling-machine", "furnace", "boiler", "generator", "fluid-turret",
      "infinity-pipe", "mining-drill", "offshore-pump", "pipe", "pipe-to-ground", "pump", "storage-tank",
      "valve", "fluid-wagon", "fusion-generator", "fusion-reactor", "reactor", "heat-exchanger"}) do
    for _, proto in pairs(data.raw[type_name] or {}) do walk(proto, {}) end
  end
  log(log_prefix .. "coperture dei tubi sostituite: " .. replaced)
end

do
  -- Serbatoio: cilindro verticale, due orientamenti come il vanilla (two_direction_only:
  -- nord = collettori in alto a sinistra e in basso a destra, est = gli altri due angoli).
  -- L'indicatore di livello ha il vetro trasparente: sotto il fondo nero (window_bg) e il
  -- fluido del gioco nel window_bounding_box.
  local s = sprites("storage-tank")
  local tank = data.raw["storage-tank"]["storage-tank"]
  local function pic(dir) return {layers = {s[dir].color, s[dir].shadow}} end
  tank.pictures.picture = {north = pic("north"), east = pic("east"), south = pic("north"), west = pic("east")}
  -- come nel vanilla lo sfondo si disegna sul window_bounding_box, senza shift proprio
  local bg = table.deepcopy(s.window_bg.color)
  bg.shift = nil
  tank.pictures.window_background = bg
  tank.window_bounding_box = s.window
  log(log_prefix .. "grafica nuova: storage-tank")
end

-- Casse: moduli di stoccaggio 1x1 (decisione del 2026-12-04, "via di mezzo"): stessa
-- capacita del vanilla (16/32/48), grafica nuova. Scala di tono chiaro/medio/scuro.
-- La cassa infinita (solo editor e scenari di prova, es. la vetrina) ha un modulo azzurro.
for _, name in pairs({"wooden-chest", "iron-chest", "steel-chest", "infinity-chest", "warehouse"}) do
  local s = sprites(name)
  local c = data.raw["container"][name] or data.raw["infinity-container"][name]
  if c then
    c.picture = {layers = {s.color, s.shadow}}
    log(log_prefix .. "grafica nuova: " .. name)
  end
end

---------------------------------------------------------------------------
-- 5. Icone (64x64) per oggetto ed entita; le ricette senza icona propria
--    usano quella del prodotto.
---------------------------------------------------------------------------
local function set_icon(proto, icon)
  if proto and icon then
    proto.icon = icon.filename
    proto.icon_size = icon.size
    proto.icons = nil
  end
end

for _, entry in pairs({
  {"assembling-machine-1", "assembling-machine"},
  {"stone-furnace", "furnace"},
  {"inserter", "inserter"},
  {"transport-belt", "transport-belt"},
  {"underground-belt", "underground-belt"},
  {"splitter", "splitter"},
  {"wooden-chest", "container"},
  {"iron-chest", "container"},
  {"steel-chest", "container"},
  {"infinity-chest", "infinity-container"},
  {"warehouse", "container"},
  {"electric-mining-drill", "mining-drill"},
  {"burner-mining-drill", "mining-drill"},
  {"offshore-pump", "offshore-pump"},
  {"boiler", "boiler"},
  {"steam-engine", "generator"},
  {"pipe", "pipe"},
  {"pipe-to-ground", "pipe-to-ground"},
  {"storage-tank", "storage-tank"},
}) do
  local name, entity_type = entry[1], entry[2]
  local icon = sprites(name).icon
  set_icon(data.raw["item"][name], icon)
  set_icon(data.raw[entity_type][name], icon)
end
log(log_prefix .. "icone nuove: assembling-machine-1, stone-furnace, inserter, transport-belt")

---------------------------------------------------------------------------
-- 6. Icone delle schede del menu (item-group, 128x128), generate da
--    tools/sheets/group_icons.py. Le altre schede restano vanilla per ora.
---------------------------------------------------------------------------
for _, group in pairs({"production", "logistics"}) do
  local g = data.raw["item-group"][group]
  if g then
    g.icon = "__industrial-reskin__/graphics/item-group/" .. group .. ".png"
    g.icon_size = 128
    g.icons = nil
  end
end

---------------------------------------------------------------------------
-- 7. Rete elettrica: logica e fili vanilla, solo grafica nuova dei pali
--    (decisione del 2026-12-03, docs/rete-elettrica.md).
---------------------------------------------------------------------------
-- Grafica dei pali: uno sprite solo (direction_count = 1) e un solo gruppo di punti di
-- aggancio dei fili, presi dal modello Blender (graphics/entity/<nome>/sprites.lua).
do
  local function pole_sprite(l)
    return {filename = l.filename, priority = "extra-high", width = l.width, height = l.height,
            shift = l.shift, scale = l.scale, draw_as_shadow = l.draw_as_shadow,
            direction_count = 1}
  end
  for _, name in pairs({"small-electric-pole", "medium-electric-pole", "substation", "big-electric-pole"}) do
    local s = sprites(name)
    local pole = data.raw["electric-pole"][name]
    local pt = s.points
    local copper = pt.wire_copper
    pole.pictures = {layers = {pole_sprite(s.color), pole_sprite(s.shadow)}}
    -- Parte alta del palo ridisegnata sopra i bracci degli inserter (che stanno in un
    -- livello piu alto degli oggetti): la base resta nell'ordine normale.
    if s.top then
      local top = pole_sprite(s.top)
      top.direction_count = nil
      pole.integration_patch = top
      pole.integration_patch_render_layer = "higher-object-above"
    end
    pole.connection_points = {{
      wire = {copper = copper.screen, red = pt.wire_red.screen, green = pt.wire_green.screen},
      shadow = {copper = copper.shadow, red = pt.wire_red.shadow, green = pt.wire_green.shadow},
    }}
    set_icon(data.raw["item"][name], s.icon)
    set_icon(pole, s.icon)
  end
  log(log_prefix .. "grafica nuova: pali elettrici")
end

-- Filo di rame e sua ombra: immagini globali (tutti i pali e l'anteprima durante il
-- trascinamento). La curva e disegnata dentro l'immagine; generate da tools/sheets/wire.py.
do
  local u = data.raw["utility-sprites"]["default"]
  local wire = require("graphics/wire/wire")   -- altezza della tela scritta da wire.py
  u.copper_wire.filename = "__industrial-reskin__/graphics/wire/copper-wire.png"
  u.copper_wire.height = wire.height
  u.wire_shadow.filename = "__industrial-reskin__/graphics/wire/wire-shadow.png"
  u.wire_shadow.height = wire.height
end
