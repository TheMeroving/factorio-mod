-- Connettori dei circuiti: centraline e portale dei nastri di tools/blender/connectors.py, con gli agganci dei fili sugli
-- isolatori. Il gioco li mostra solo quando la struttura e collegata.
local C = require("graphics/connectors/sheets")
local DIR = "__industrial-reskin__/graphics/connectors/"
local EMPTY = {filename = "__core__/graphics/empty.png", priority = "low", width = 1, height = 1}

local function add(a, b) return {a[1] + b[1], a[2] + b[2]} end

local function light(name, at)
  return {filename = DIR .. "light-" .. name .. ".png", priority = "low", size = 48, scale = 0.5, shift = at, draw_as_glow = true}
end

local function lights(s, p, o)
  local status, read = add(p.status, o), add(p.read, o)
  s.led_red, s.led_green, s.led_blue, s.led_blue_off = light("red", status), light("green", status), light("read", read), EMPTY
  s.led_light, s.red_green_led_light_offset, s.blue_led_light_offset = {intensity = 0, size = 0.9}, status, read
  return s
end

local function wires(p, o)
  return {wire = {red = add(p.red, o), green = add(p.green, o)}, shadow = {red = add(p.red_shadow, o), green = add(p.green_shadow, o)}}
end

-- Centralina con il piede nel punto {x, y} (caselle dal centro della struttura). ground = poggia a terra, con ombra vera.
local function box(kind, x, y, ground, layer, order)
  local p, o = C.kinds[kind], {x, y}
  local function sheet(file, c, row, shadow)
    return {filename = DIR .. file .. ".png", priority = "low", width = c.width, height = c.height, x = p.column * c.width, y = row * c.height,
            scale = 0.5, shift = add(c.shift, o), draw_as_shadow = shadow}
  end
  return {points = wires(p, o), sprites = lights({
    connector_main = sheet("boxes", C.boxes, ground and 1 or 0),
    connector_shadow = ground and sheet("boxes-shadow", C.boxes_shadow, 0, true) or nil,
    render_layer = layer, secondary_draw_order = order,
  }, p, o)}
end

-- Punti di montaggio: uno per tutti i versi, o uno per verso (nord, est, sud, ovest).
local CHEST = {"parete_s", 0.17, 0.30, true}
local AT = {
  ["wooden-chest"] = CHEST, ["iron-chest"] = CHEST, ["steel-chest"] = CHEST, ["infinity-chest"] = CHEST, ["passive-provider-chest"] = CHEST,
  ["active-provider-chest"] = CHEST, ["storage-chest"] = CHEST, ["buffer-chest"] = CHEST, ["requester-chest"] = CHEST,
  ["warehouse"] = {"parete_s", 1.08, 1.24},
  ["small-lamp"] = {"parete_s", 0, 0.14, true}, ["programmable-speaker"] = {"parete_s", 0, 0.13, true},
  ["stone-furnace"] = {"parete", 0.68, 0.42}, ["steel-furnace"] = {"piano", 0.72, 0.76}, ["electric-furnace"] = {"piano", -0.56, 1.18},
  ["accumulator"] = {"piano", 0.6, 0.74}, ["lab"] = {"piano", 1.17, 1.16}, ["radar"] = {"piano", 0.1, 1.18}, ["centrifuge"] = {"piano", 1.2, 1.24},
  ["nuclear-reactor"] = {"piano", 0.67, 2.22}, ["roboport"] = {"piano", 0.47, 1.7}, ["cargo-landing-pad"] = {"piano", -1.47, 3.72},
  ["rocket-silo"] = {"piano", 2.85, 4.1},
  ["assembling-machine-1"] = {"parete", 1.12, 0.66}, ["assembling-machine-2"] = {"parete", 1.12, 0.66}, ["assembling-machine-3"] = {"parete", 1.12, 0.66},
  ["boiler"] = {{"piano_s", 0.79, 0.82}, {"piano_s", 0.62, 1.32}, {"piano_s", 0.72, 0.84}, {"piano_s", -0.35, 1.35}},
  ["heat-exchanger"] = {{"piano_s", 0.58, 0.82}, {"piano", -0.5, 0.5}, {"piano", 0.6, -0.8}, {"piano", 0.5, 0.55}},
  ["offshore-pump"] = {{"piano_s", -0.3, 0.3}, {"piano_s", -0.2, 0.4}, {"piano_s", -0.3, 0.3}, {"piano_s", 0.2, 0.4}},
  ["pump"] = {{"piano_s", 0.28, 0.62}, {"piano_s", -0.55, 0.34}, {"piano_s", 0.28, 0.62}, {"piano_s", 0.55, 0.34}},
  ["storage-tank"] = {{"piano", -0.95, 1.22}, {"piano", 0.95, 1.22}, {"piano", -0.95, 1.22}, {"piano", 0.95, 1.22}},
  ["pipe-to-ground"] = {{"parete_s", 0, 0.48, true}, {"parete_s", -0.2, 0.48, true}, {"parete_s", 0.27, 0.16, true}, {"parete_s", 0.2, 0.48, true}},
  ["oil-refinery"] = {"piano", 1.5, 2.25}, ["chemical-plant"] = {"piano", 0.5, 1.22},
  ["electric-mining-drill"] = {"piano_s", 0.56, 1.24}, ["pumpjack"] = {"piano", -0.42, 1.22},
  ["burner-mining-drill"] = {{"piano_s", 0.42, 0.78}, {"piano_s", 0.05, 0.82}, {"piano_s", -0.3, 0.82}, {"piano_s", 0.1, 0.8}},
  ["train-stop"] = {{"piano_s", 0.2, 0.84}, {"piano_s", 0.2, 0.84}, {"piano_s", 0.15, 0.84}, {"piano_s", 0.62, -0.3}},
}
for _, t in pairs({"", "fast-", "express-"}) do
  local front, side = {"parete_s", 0, -0.04}, {"parete_s", 0, 0.80, true}
  AT[t .. "splitter"] = {front, side, front, side}
end
for _, t in pairs({"burner-", "", "long-handed-", "fast-", "bulk-"}) do AT[t .. "inserter"] = {"piano_s", 0.36, 0.1, true} end   -- in alto: una cassa a sud copre il fronte
for name, kind in pairs({pipe = "tubo", ["infinity-pipe"] = "tubo", ["heat-pipe"] = "caldo"}) do
  AT[name] = {}
  for m = 0, 15 do                                                    -- bit: nord 1, est 2, sud 4, ovest 8
    local ns, ew = m % 2 + math.floor(m / 4) % 2, math.floor(m / 2) % 2 + math.floor(m / 8)
    local at = {kind .. (ns == 0 and ew > 0 and "_x" or "_y"), 0, 0, true}
    if kind == "tubo" and m == 10 then at[2] = 0.28 elseif kind == "tubo" and m == 5 then at[3] = 0.36 end   -- accanto all'oblo
    AT[name][m + 1] = at
  end
end

-- Le altre strutture con la scatoletta universale del gioco: centralina da parete nello stesso punto.
local function replace(c)
  if not c then return end
  local s = c.sprites and c.sprites.connector_main
  if s and s.filename and s.filename:find("ccm-universal", 1, true) then
    local at = s.shift or {0, 0}
    local n = box("parete_s", at[1] or at.x, (at[2] or at.y) + 0.14, false, c.sprites.render_layer, c.sprites.secondary_draw_order)
    c.sprites, c.points = n.sprites, n.points
  end
end

for kind in pairs(defines.prototypes.entity) do
  for name, e in pairs(data.raw[kind] or {}) do
    local at, old = AT[name], e.circuit_connector
    if old and at then
      local list = old[1] ~= nil
      local function one(i)
        local a, was = type(at[1]) == "table" and (at[i] or at[(i - 1) % #at + 1]) or at, list and old[i] or old
        local s = was.sprites or {}
        local layer = s.render_layer
        if kind == "inserter" then layer = "object" end              -- sul pavimento, come nel gioco, la base la coprirebbe
        return box(a[1], a[2], a[3], a[4], layer, s.secondary_draw_order)
      end
      local new = {}                                                 -- tabella nuova: il gioco usa la stessa per strutture diverse
      if list then for i = 1, #old do new[i] = one(i) end else new = one(1) end
      e.circuit_connector = new
    elseif old then
      if old[1] then for _, c in pairs(old) do replace(c) end else replace(old) end
    end
  end
end

-- Nastri: portale sopra il nastro. Varianti: incrocio, orizzontale, verticale, curve SE, SO, NE, NO.
local function rows(file, c, shadow)
  return {sheet = {filename = DIR .. file .. ".png", priority = "low", width = c.width, height = c.height, line_length = 4, frame_count = 4,
                   variation_count = 7, scale = 0.5, shift = c.shift, draw_as_shadow = shadow}}
end
local function scan(file, w, n, lines)
  return {filename = DIR .. file .. ".png", priority = "low", width = w, height = 64, frame_count = n, line_length = lines, scale = 0.5,
          blend_mode = "additive", draw_as_glow = true}
end
for _, t in pairs({"", "fast-", "express-"}) do
  local e = data.raw["transport-belt"][t .. "transport-belt"]
  if e and e.connector_frame_sprites then
    local f = table.deepcopy(e.connector_frame_sprites)
    f.frame_main, f.frame_shadow = rows("belt", C.belt), rows("belt-shadow", C.belt_shadow, true)
    f.frame_back_patch = {sheet = {filename = EMPTY.filename, width = 1, height = 1, variation_count = 1, repeat_count = 3}}
    f.frame_main_scanner = scan("scan", 24, 8, 8)
    f.frame_main_scanner_nw_ne, f.frame_main_scanner_sw_se = scan("scan-nw-ne", 64, 32, 8), scan("scan-sw-se", 64, 32, 8)
    for _, k in pairs({"", "cross_"}) do
      f["frame_main_scanner_" .. k .. "horizontal_start_shift"], f["frame_main_scanner_" .. k .. "horizontal_end_shift"] = {-0.3, 0}, {0.3, 0}
      f["frame_main_scanner_" .. k .. "vertical_start_shift"], f["frame_main_scanner_" .. k .. "vertical_end_shift"] = {0, -0.3}, {0, 0.3}
      f["frame_main_scanner_" .. k .. "horizontal_y_scale"], f["frame_main_scanner_" .. k .. "vertical_y_scale"] = 1, 1
    end
    e.connector_frame_sprites = f
    e.circuit_connector = {}
    for i, p in pairs(C.belt_points) do
      e.circuit_connector[i] = {points = wires(p, {0, 0}), sprites = lights({}, p, {0, 0})}
    end
  end
end

-- Piazzola: i raccordi del gioco servono solo a unirla ai moduli di carico di Space Age; senza, restano pezzi sparsi sul bordo.
local pad = data.raw["cargo-landing-pad"] and data.raw["cargo-landing-pad"]["cargo-landing-pad"]
if pad and pad.graphics_set and not next(data.raw["cargo-bay"] or {}) then pad.graphics_set.connections = nil end
