-- Prova della rete elettrica: collegamenti, statistiche, screenshot dei pali e dei fili.
-- Scrive script-output/power-check/report.txt e scatta screenshot dei fili.

local report = {}
local function say(s) report[#report + 1] = s end

local function make(surface, name, pos)
  local e = surface.create_entity({name = name, position = pos, force = "player", raise_built = true})
  if not e then say("NON CREATO: " .. name .. " in " .. serpent.line(pos)) end
  return e
end

local function build(surface)
  local area = {{-32, -18}, {40, 20}}
  for _, e in pairs(surface.find_entities_filtered({area = area})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -32, 40 do for y = -18, 20 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  surface.set_tiles(tiles)

  local p = {}
  -- rete alimentata
  local eei = make(surface, "electric-energy-interface", {-10, 0})
  storage.main_source = eei
  eei.power_production = 1e9
  eei.electric_buffer_size = 1e9
  p.small_1 = make(surface, "small-electric-pole", {-7.5, 0.5})
  p.small_2 = make(surface, "small-electric-pole", {-2.5, 0.5})
  local am1 = make(surface, "assembling-machine-1", {-4.5, -2.5})
  am1.set_recipe("iron-gear-wheel")
  p.big_1 = make(surface, "big-electric-pole", {2, 1})
  p.big_2 = make(surface, "big-electric-pole", {28, 1})
  p.medium = make(surface, "medium-electric-pole", {32.5, 0.5})
  p.substation = make(surface, "substation", {36, -4})
  local am2 = make(surface, "assembling-machine-1", {34.5, 3.5})
  am2.set_recipe("iron-gear-wheel")
  -- rete isolata, senza sorgente
  p.isolated = make(surface, "small-electric-pole", {-20.5, 0.5})
  local am3 = make(surface, "assembling-machine-1", {-20.5, -2.5})
  am3.set_recipe("iron-gear-wheel")
  -- rete con sorgente ma senza consumatori
  local eei3 = make(surface, "electric-energy-interface", {-10, 10})
  eei3.power_production = 1e9
  eei3.electric_buffer_size = 1e9
  p.no_consumers = make(surface, "small-electric-pole", {-7.5, 10.5})
  -- rete con poca energia: sorgente da 1 kW per una macchina da 75 kW
  local eei4 = make(surface, "electric-energy-interface", {10, 10})
  eei4.power_production = 1000 / 60
  eei4.electric_buffer_size = 1000 / 60
  p.low_power = make(surface, "small-electric-pole", {12.5, 10.5})
  local am4 = make(surface, "assembling-machine-1", {14.5, 7.5})
  am4.set_recipe("iron-gear-wheel")
  am4.insert({name = "iron-plate", count = 50})
  storage.am_low = am4
  -- griglia 4x4 di pali piccoli (passo 6): mostra l'effetto "griglia" dei fili
  for gx = 0, 3 do for gy = 0, 3 do
    make(surface, "small-electric-pole", {-26.5 + gx * 6, -13.5 + gy * 6})
  end end
  storage.poles = p
end

local function copper_links(pole)
  local out = {}
  local ok, err = pcall(function()
    local c = pole.get_wire_connector(defines.wire_connector_id.pole_copper, false)
    if c then
      for _, conn in pairs(c.connections) do
        out[#out + 1] = conn.target.owner.name .. "@" .. string.format("%.1f,%.1f",
          conn.target.owner.position.x, conn.target.owner.position.y)
      end
    end
  end)
  if not ok then out[#out + 1] = "ERRORE " .. tostring(err) end
  return out
end

local function sum(t) local s = 0; for _, v in pairs(t or {}) do s = s + v end; return s end

local function stats(pole)
  local ok, res = pcall(function()
    local st = pole.electric_network_statistics
    return {input = sum(st.input_counts), output = sum(st.output_counts)}
  end)
  return ok and res or {err = tostring(res)}
end

script.on_event(defines.events.on_player_created, function(e)
  build(game.get_player(e.player_index).surface)
  storage.built_at = game.tick
end)

script.on_event(defines.events.on_tick, function(e)
  if not storage.built_at then return end
  local t = e.tick - storage.built_at
  if t == 60 then
    storage.first = {}
    for k, pole in pairs(storage.poles) do storage.first[k] = stats(pole) end
  end
  if t == 180 then
    say("== Verifica 1-2: collegamenti di rame (logica) per palo")
    for k, pole in pairs(storage.poles) do
      say(string.format("%-11s rete=%s collegato_rete=%s fili: %s", k,
        tostring(pole.electric_network_id), tostring(pole.is_connected_to_electric_network()),
        table.concat(copper_links(pole), " ")))
    end
    say("== Verifica 3: statistiche della rete (somme cumulative; delta tra tick 60 e 180)")
    for k, pole in pairs(storage.poles) do
      local a, b = storage.first[k], stats(pole)
      if b.err then say(k .. " ERRORE " .. b.err) else
        say(string.format("%-11s input +%.0f  output +%.0f", k, b.input - (a.input or 0),
          b.output - (a.output or 0)))
      end
    end
    local names = {}
    for k, v in pairs(defines.entity_status) do names[v] = k end
    say("stato della macchina sulla rete debole: " .. tostring(names[storage.am_low.status]))
    helpers.write_file("power-check/report.txt", table.concat(report, "\n") .. "\n", false)
    for i, pos in pairs({{x = -6, y = -1}, {x = 30, y = -1}}) do
      game.take_screenshot({surface = game.surfaces[1], position = pos, resolution = {x = 1400, y = 700},
        zoom = 1.5, daytime = 0, path = "power-check/wires-" .. i .. ".png",
        show_entity_info = false, force_render = true})
    end
  end
  -- Verifica 4: palo piccolo in mano, cursore vicino alla rete
  if t == 185 then
    local pl = game.get_player(1)
    pl.teleport({-5, 0})
    pl.cursor_stack.set_stack({name = "small-electric-pole", count = 10})
  end
  if t == 190 then
    game.take_screenshot({player = game.get_player(1), surface = game.surfaces[1],
      position = {x = -5, y = 0}, resolution = {x = 1400, y = 800}, zoom = 1.5, daytime = 0,
      path = "power-check/holding-pole.png", show_gui = false, force_render = true})
  end
  -- Primo piano dei pali (zoom 3) di giorno e di notte.
  if t == 125 then
    for _, pos in pairs({{x = -5, y = -1}, {x = 2, y = -1}, {x = 34, y = -2}}) do
      for _, dt in pairs({0, 0.5}) do
        game.take_screenshot({surface = game.surfaces[1], position = pos, resolution = {x = 800, y = 600},
          zoom = 3, daytime = dt, path = string.format("power-check/pali-%d-%d-%s.png", pos.x, pos.y, dt == 0 and "giorno" or "notte"),
          show_entity_info = false, force_render = true})
      end
    end
  end
  if t == 130 then
    game.take_screenshot({surface = game.surfaces[1], position = {x = -17.5, y = -4.5},
      resolution = {x = 1200, y = 1200}, zoom = 2, daytime = 0, path = "power-check/griglia.png",
      show_entity_info = false, force_render = true})
  end
  if t == 200 then helpers.write_file("power-check/done.txt", "ok") end
end)
