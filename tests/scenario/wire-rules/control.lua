-- Prova delle regole di collegamento automatico dei pali (palo piccolo, portata 7,5).
-- I pali vengono creati uno alla volta, come li piazzerebbe un giocatore; dopo ogni
-- caso si scrive quali fili esistono. Report in script-output/wire-rules/report.txt.

local out = {}
local function say(s) out[#out + 1] = s end

local function wires_of(pole, names)
  local list = {}
  local c = pole.get_wire_connector(defines.wire_connector_id.pole_copper, false)
  for _, conn in pairs(c and c.connections or {}) do
    local hidden = conn.origin == defines.wire_origin.script
    list[#list + 1] = (names[conn.target.owner.unit_number] or "?") .. (hidden and "(inv)" or "")
  end
  table.sort(list)
  return list
end

storage.cases = storage.cases or {}

local function source(surface, pos)
  local e = surface.create_entity({name = "electric-energy-interface", position = pos, force = "player",
    raise_built = true})
  e.power_production = 1e6
  e.electric_buffer_size = 1e6
  return e
end

local function case(surface, title, positions, after, sources_before)
  for _, pos in pairs(sources_before or {}) do source(surface, pos) end
  local names, poles = {}, {}
  for i, pos in pairs(positions) do
    local p = surface.create_entity({name = "small-electric-pole", position = pos, force = "player", raise_built = true})
    local label = string.char(64 + i)   -- A, B, C...
    names[p.unit_number] = label
    poles[#poles + 1] = {label = label, pole = p}
  end
  if after then after(poles, names) end
  storage.cases[#storage.cases + 1] = {title = title, poles = poles, names = names}
end

-- Report: fili per palo e controllo della regola "collegato => almeno un filo visibile".
local function report()
  local violations = 0
  for _, cs in pairs(storage.cases) do
    say("== " .. cs.title)
    for _, e in pairs(cs.poles) do
      if e.pole.valid then
        local w = wires_of(e.pole, cs.names)
        local visible = 0
        for _, x in pairs(w) do if not x:find("%(inv%)") then visible = visible + 1 end end
        local bad = #w > 0 and visible == 0
        if bad then violations = violations + 1 end
        say(string.format("  %s (%.1f, %.1f): %d fili, %d visibili -> %s%s", e.label, e.pole.position.x,
          e.pole.position.y, #w, visible, table.concat(w, " "), bad and "   <== VIOLAZIONE" or ""))
      else
        say("  " .. e.label .. ": rimosso")
      end
    end
  end
  say("")
  say("VIOLAZIONI (palo collegato senza fili visibili): " .. violations)
  -- Regola 4: in una rete con fonte, seguendo i fili visibili si arriva a una fonte.
  local s = game.surfaces[1]
  local all = s.find_entities_filtered({type = "electric-pole"})
  local is_src, net_has_src, adj = {}, {}, {}
  for _, pole in pairs(all) do
    local d = pole.prototype.get_supply_area_distance()
    local p = pole.position
    if s.count_entities_filtered({area = {{p.x - d, p.y - d}, {p.x + d, p.y + d}},
        type = "electric-energy-interface", limit = 1}) > 0 then
      is_src[pole.unit_number] = true
      net_has_src[pole.electric_network_id] = true
    end
    adj[pole.unit_number] = {}
    local c = pole.get_wire_connector(defines.wire_connector_id.pole_copper, false)
    for _, conn in pairs(c and c.connections or {}) do
      if conn.origin ~= defines.wire_origin.script then
        adj[pole.unit_number][#adj[pole.unit_number] + 1] = conn.target.owner.unit_number
      end
    end
  end
  local reached, queue = {}, {}
  for u in pairs(is_src) do reached[u] = true; queue[#queue + 1] = u end
  local h = 1
  while h <= #queue do
    for _, v in pairs(adj[queue[h]] or {}) do
      if not reached[v] then reached[v] = true; queue[#queue + 1] = v end
    end
    h = h + 1
  end
  local missing = 0
  for _, pole in pairs(all) do
    if net_has_src[pole.electric_network_id] and not reached[pole.unit_number] then
      missing = missing + 1
      say(string.format("  NON ARRIVA ALLA FONTE: palo in (%.1f, %.1f)", pole.position.x, pole.position.y))
    end
  end
  say("VIOLAZIONI (palo che seguendo i fili visibili non arriva alla fonte): " .. missing)
end

script.on_event(defines.events.on_player_created, function()
  local s = game.surfaces[1]
  for _, e in pairs(s.find_entities_filtered({area = {{-10, -10}, {140, 40}}})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -10, 140 do for y = -10, 40 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  s.set_tiles(tiles)

  case(s, "1. Tre pali in fila a 4 caselle (A-C a 8, fuori portata)", {{0.5, 0.5}, {4.5, 0.5}, {8.5, 0.5}})
  case(s, "2. Triangolo: tutti a portata fra loro (lato 3)", {{20.5, 10.5}, {23.5, 10.5}, {22.5, 13.5}})
  case(s, "3. Quadrato di lato 3 (diagonale 4,2: tutti a portata)", {{30.5, 20.5}, {33.5, 20.5}, {30.5, 23.5}, {33.5, 23.5}})
  case(s, "4. C fra due reti separate (A e B a 12, C a 6 da entrambi)", {{40.5, 0.5}, {52.5, 0.5}, {46.5, 0.5}})
  case(s, "5. Gruppo fitto: 8 pali su un anello di raggio 3, poi I al centro",
    {{63.5, 0.5}, {65.6, 1.4}, {66.5, 3.5}, {65.6, 5.6}, {63.5, 6.5}, {61.4, 5.6}, {60.5, 3.5}, {61.4, 1.4}, {63.5, 3.5}})
  case(s, "6. Fila di tre, poi si toglie quello centrale (B)", {{80.5, 0.5}, {84.5, 0.5}, {88.5, 0.5}},
    function(poles) poles[2].pole.destroy({raise_destroy = true}) end)
  case(s, "7. Come 6 ma A e C a 7 (entro la portata): si toglie B", {{100.5, 0.5}, {104, 0.5}, {107.5, 0.5}},
    function(poles) poles[2].pole.die() end)
  case(s, "8. Gruppo fitto, poi si toglie il centro (I)",
    {{63.5, 15.5}, {65.5, 16.5}, {66.5, 18.5}, {65.5, 20.5}, {63.5, 21.5}, {61.5, 20.5}, {60.5, 18.5}, {61.5, 16.5}, {63.5, 18.5}},
    function(poles) poles[9].pole.destroy({raise_destroy = true}) end)
  case(s, "9. Gruppo fitto, poi si toglie un palo del bordo (B)",
    {{83.5, 15.5}, {85.5, 16.5}, {86.5, 18.5}, {85.5, 20.5}, {83.5, 21.5}, {81.5, 20.5}, {80.5, 18.5}, {81.5, 16.5}, {83.5, 18.5}},
    function(poles) poles[2].pole.destroy({raise_destroy = true}) end)
  case(s, "10. Catena fitta di 5 (passo 3), poi si toglie il centro (C)",
    {{100.5, 15.5}, {103.5, 15.5}, {106.5, 15.5}, {109.5, 15.5}, {112.5, 15.5}},
    function(poles) poles[3].pole.destroy({raise_destroy = true}) end)
  case(s, "11. Ramo morto: S sulla fonte, Y isolato, X piu vicino a Y che a S",
    {{4.5, 32.5}, {16.5, 32.5}, {11.5, 32.5}}, nil, {{2, 32}})
  case(s, "12. Gruppo fitto senza fonte, poi fonte vicino a un palo del bordo",
    {{43.5, 30.5}, {45.5, 31.5}, {46.5, 33.5}, {45.5, 35.5}, {43.5, 36.5}, {41.5, 35.5}, {40.5, 33.5}, {41.5, 31.5}, {43.5, 33.5}},
    function() source(s, {48, 31}) end)
  storage.report_at = game.tick + 10
  storage.shot = game.tick + 30
end)

script.on_event(defines.events.on_tick, function(e)
  if storage.report_at and e.tick == storage.report_at then
    report()
    helpers.write_file("wire-rules/report.txt", table.concat(out, "\n") .. "\n", false)
  end
  if storage.shot and e.tick == storage.shot then
    for _, c in pairs({{x = 32, y = 22, n = "quadrato"}, {x = 63.5, y = 3.5, n = "gruppo"}, {x = 4.5, y = 0, n = "fila"},
        {x = 46.5, y = 0, n = "reti-separate"}, {x = 83.5, y = 18.5, n = "gruppo-senza-bordo"},
        {x = 106.5, y = 15.5, n = "catena-senza-centro"}, {x = 10, y = 32, n = "ramo-morto"},
        {x = 44, y = 33.5, n = "fonte-aggiunta"}}) do
      game.take_screenshot({surface = game.surfaces[1], position = {x = c.x, y = c.y - 1.5},
        resolution = {x = 700, y = 600}, zoom = 2, daytime = 0, path = "wire-rules/" .. c.n .. ".png",
        show_entity_info = false, force_render = true})
    end
  end
  if storage.shot and e.tick == storage.shot + 5 then helpers.write_file("wire-rules/done.txt", "ok") end
end)
