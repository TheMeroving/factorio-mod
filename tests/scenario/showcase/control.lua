-- Scenario vetrina: una piccola fabbrica sempre al lavoro per guardare la grafica
-- del mod in movimento. Si apre dal menu del gioco: Gioca > Scenari > showcase.
-- Casse infinite in ingresso (rifornimento continuo) e in uscita (svuotamento),
-- quindi la produzione non si ferma mai. Ciclo giorno/notte normale.

local errors = {}

local function try(label, fn)
  local ok, err = pcall(fn)
  if not ok then errors[#errors + 1] = label .. ": " .. tostring(err) end
end

local function source(surface, pos, items)
  local c = surface.create_entity({name = "infinity-chest", position = pos, force = "player"})
  for i, it in pairs(items) do
    c.set_infinity_container_filter(i, {name = it[1], count = it[2], mode = "at-least"})
  end
  return c
end

local function sink(surface, pos)
  local c = surface.create_entity({name = "infinity-chest", position = pos, force = "player"})
  c.remove_unfiltered_items = true
  return c
end

-- In 2.1 la direzione dell'inserter e il lato di presa: "west" prende a ovest e
-- posa a est, quindi gli oggetti scorrono da ovest verso est.
local function inserter(surface, pos)
  return surface.create_entity({name = "inserter", position = pos, force = "player",
                                direction = defines.direction.west})
end

local function pole(surface, pos)
  return surface.create_entity({name = "small-electric-pole", position = pos, force = "player", raise_built = true})
end

local function build(surface)
  local area = {{-10, -8}, {33, 32}}
  for _, e in pairs(surface.find_entities_filtered({area = area})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -10, 33 do for y = -8, 32 do
    tiles[#tiles + 1] = {name = (x + y) % 2 == 0 and "refined-concrete" or "concrete", position = {x, y}}
  end end
  surface.set_tiles(tiles)

  local eei = surface.create_entity({name = "electric-energy-interface", position = {-4, 2}, force = "player"})
  eei.power_production = 1e9
  eei.electric_buffer_size = 1e9
  pole(surface, {-1.5, 2.5})

  -- File 1-4: minerale + carbone -> fornace -> assembler (ingranaggi) -> uscita.
  for row = 0, 3 do
    local r = row * 5
    try("fila " .. row, function()
      source(surface, {0.5, r + 0.5}, {{"iron-ore", 100}, {"coal", 50}})
      inserter(surface, {1.5, r + 0.5})
      surface.create_entity({name = "stone-furnace", position = {3, r + 1}, force = "player"})
      inserter(surface, {4.5, r + 0.5})
      local am = surface.create_entity({name = "assembling-machine-1", position = {6.5, r + 0.5}, force = "player"})
      am.set_recipe("iron-gear-wheel")
      inserter(surface, {8.5, r + 0.5})
      sink(surface, {9.5, r + 0.5})
      for _, x in pairs({1.5, 4.5, 8.5}) do pole(surface, {x, r + 2.5}) end
    end)
  end

  -- Fila 5: assembler sempre al lavoro (piastre gia pronte).
  local r = 20
  try("fila assembler", function()
    source(surface, {0.5, r + 0.5}, {{"iron-plate", 200}})
    inserter(surface, {1.5, r + 0.5})
    local am = surface.create_entity({name = "assembling-machine-1", position = {3.5, r + 0.5}, force = "player"})
    am.set_recipe("iron-gear-wheel")
    inserter(surface, {5.5, r + 0.5})
    sink(surface, {6.5, r + 0.5})
    for _, x in pairs({1.5, 5.5}) do pole(surface, {x, r + 2.5}) end
  end)

  -- Fila 6: nastro con inserter alle due estremita.
  r = 25
  try("fila nastro", function()
    source(surface, {0.5, r + 0.5}, {{"iron-plate", 200}})
    inserter(surface, {1.5, r + 0.5})
    for x = 2, 12 do
      surface.create_entity({name = "transport-belt", position = {x + 0.5, r + 0.5}, force = "player",
                             direction = defines.direction.east})
    end
    inserter(surface, {13.5, r + 0.5})
    sink(surface, {14.5, r + 0.5})
    for _, x in pairs({1.5, 7.5, 13.5}) do pole(surface, {x, r + 1.5}) end
  end)

  -- Giacimenti per provare le trivelle (a est della fabbrica): ferro, rame, carbone su
  -- terra battuta. Una trivella elettrica e una a combustibile gia al lavoro, con una cassa
  -- infinita che svuota l'uscita; il resto dei campi e libero.
  try("giacimenti", function()
    local fields = {{"iron-ore", 16, 1, 23, 8}, {"copper-ore", 16, 10, 23, 17}, {"coal", 16, 20, 23, 27}}
    local ground = {}
    for _, f in pairs(fields) do
      for x = f[2] - 1, f[4] + 1 do for y = f[3] - 1, f[5] + 1 do
        ground[#ground + 1] = {name = "dirt-4", position = {x, y}}
      end end
    end
    surface.set_tiles(ground)
    for _, f in pairs(fields) do
      for x = f[2], f[4] do for y = f[3], f[5] do
        surface.create_entity({name = f[1], position = {x + 0.5, y + 0.5}, amount = 100000})
      end end
    end
    surface.create_entity({name = "medium-electric-pole", position = {15.5, 3.5}, force = "player", raise_built = true})
    surface.create_entity({name = "electric-mining-drill", position = {18.5, 3.5}, force = "player",
                           direction = defines.direction.north})
    sink(surface, {18.5, 1.5})
    local b = surface.create_entity({name = "burner-mining-drill", position = {18, 22}, force = "player",
                                     direction = defines.direction.north})
    b.insert({name = "coal", count = 50})
    sink(surface, {17.5, 20.5})
  end)

  -- Laghetto per provare la centrale a vapore (pompa, caldaia, motori), a est dei giacimenti.
  try("lago", function()
    local water = {}
    for x = 26, 29 do for y = 1, 12 do water[#water + 1] = {name = "water", position = {x, y}} end end
    surface.set_tiles(water)
  end)

  -- Linea d'acqua: pompa sulla riva sud del laghetto, tubi con le finestre (acqua visibile),
  -- una coppia di tubi sotterranei e un tratto finale con il terminale.
  try("tubi", function()
    surface.create_entity({name = "offshore-pump", position = {27.5, 13.5}, direction = defines.direction.north,
                           force = "player"})
    for y = 14, 17 do surface.create_entity({name = "pipe", position = {27.5, y + 0.5}, force = "player"}) end
    surface.create_entity({name = "pipe-to-ground", position = {27.5, 18.5}, direction = defines.direction.north,
                           force = "player"})
    surface.create_entity({name = "pipe-to-ground", position = {27.5, 23.5}, direction = defines.direction.south,
                           force = "player"})
    for y = 24, 27 do surface.create_entity({name = "pipe", position = {27.5, y + 0.5}, force = "player"}) end
    -- caldaia rivolta a nord: l'acqua entra dal lato ovest (fila in basso, accanto al
    -- tubo in 27.5, 27.5), il vapore uscirebbe a nord; carbone per vederla accesa
    local boiler = surface.create_entity({name = "boiler", position = {29.5, 27}, direction = defines.direction.north,
                                          force = "player"})
    boiler.insert({name = "coal", count = 50})
    -- serbatoio a est della linea: collegamento ovest (in alto a sinistra) sul tubo in 27.5, 15.5
    surface.create_entity({name = "storage-tank", position = {29.5, 16.5}, direction = defines.direction.north,
                           force = "player"})
  end)
end

script.on_event(defines.events.on_player_created, function(e)
  local p = game.get_player(e.player_index)
  build(p.surface)
  storage.built_at = game.tick
  try("camera", function()
    p.teleport({7, 11})
    p.zoom = 1.2
  end)
  for _, name in pairs({"assembling-machine-1", "stone-furnace", "inserter"}) do
    p.force.recipes[name].enabled = true
  end
  -- Inventario per provare a mano: pali di tutti i tipi e le entita con grafica nostra.
  for _, it in pairs({{"small-electric-pole", 50}, {"medium-electric-pole", 50},
      {"big-electric-pole", 50}, {"substation", 20}, {"assembling-machine-1", 20},
      {"stone-furnace", 20}, {"inserter", 50}, {"transport-belt", 200}, {"underground-belt", 50}, {"splitter", 50},
      {"wooden-chest", 20}, {"iron-chest", 20}, {"steel-chest", 20}, {"warehouse", 10},
      {"burner-mining-drill", 20}, {"electric-mining-drill", 20}, {"coal", 100},
      {"offshore-pump", 10}, {"boiler", 10}, {"steam-engine", 20}, {"pipe", 100}, {"pipe-to-ground", 20},
      {"storage-tank", 10}}) do
    try("inventario " .. it[1], function() p.insert({name = it[1], count = it[2]}) end)
  end
  try("barra rapida", function()
    for i, name in pairs({"small-electric-pole", "medium-electric-pole", "big-electric-pole", "substation"}) do
      p.set_quick_bar_slot(1, i, name)
    end
  end)
  p.print("Vetrina industrial-reskin: fabbrica sempre al lavoro. WASD per muoversi, rotella per lo zoom.")
  if #errors > 0 then
    for _, err in pairs(errors) do p.print("[errore] " .. err) end
    helpers.write_file("showcase-errors.txt", table.concat(errors, "\n"), false)
  end
end)

-- Autocontrollo 10 secondi dopo la costruzione (non al tick 0: on_nth_tick scatta anche
-- li, prima che il gioco abbia simulato qualcosa): stato delle macchine in
-- script-output/showcase-status.txt e un'immagine dell'impianto. Non chiude il gioco.
script.on_event(defines.events.on_tick, function(e)
  if not storage.built_at or storage.checked or e.tick < storage.built_at + 600 then return end
  storage.checked = true
  local names = {}
  for k, v in pairs(defines.entity_status) do names[v] = k end
  local counts = {}
  for _, ent in pairs(game.surfaces[1].find_entities_filtered({
      name = {"stone-furnace", "assembling-machine-1", "inserter", "boiler"}})) do
    local key = ent.name .. " " .. (names[ent.status] or "?")
    counts[key] = (counts[key] or 0) + 1
  end
  local lines = {}
  for k, v in pairs(counts) do lines[#lines + 1] = k .. ": " .. v end
  table.sort(lines)
  helpers.write_file("showcase-status.txt", table.concat(lines, "\n") .. "\n", false)
  for i, dt in pairs({0, 8, 16}) do
    -- primo piano: pali vicino agli inserter (ordine di disegno) e agganci dei fili
    game.take_screenshot({surface = game.surfaces[1], position = {x = 5, y = 1.5},
      resolution = {x = 900, y = 600}, zoom = 3, path = "showcase-zoom-" .. i .. ".png",
      show_entity_info = false, force_render = true})
  end
  game.take_screenshot({surface = game.surfaces[1], position = {x = 28.5, y = 22},
    resolution = {x = 640, y = 1000}, zoom = 2, path = "showcase-acqua.png",
    show_entity_info = false, force_render = true})
  game.take_screenshot({surface = game.surfaces[1], position = {x = 7, y = 13},
    resolution = {x = 1400, y = 1100}, zoom = 1, path = "showcase-check.png",
    show_entity_info = false, force_render = true})
end)
