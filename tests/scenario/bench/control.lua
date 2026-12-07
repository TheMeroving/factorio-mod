-- Mappa per le misure (docs/brief.md, Fase 5): la vetrina piu' un terreno naturale a seme fisso. Va lanciata SENZA
-- il mod, cosi' lo stesso salvataggio si carica con e senza; scrive un salvataggio per ogni inquadratura.
-- Le strutture solo del mod (magazzino) mancano in tutti e due i casi.
local V = require("vetrina")
local loaded = false                                  -- nei salvataggi caricati la regia sta ferma
script.on_load(function() loaded = true end)
local VIEWS = {{"fabbrica", 1, 40, 34, 0.5}, {"tutto", 1, 60, 45, 0.25}, {"vicino", 1, 30, 20, 1}, {"natura", "mappa", 40, 40, 0.3}}

script.on_event(defines.events.on_player_created, function(e)
  local p = game.get_player(e.player_index)
  if p.character then p.character.destroy() end
  p.set_controller({type = defines.controllers.god})
  V.start(p)
  local m = game.surfaces[1].map_gen_settings
  m.seed = 4242; m.property_expression_names = {["control:moisture:frequency"] = "4", ["control:aux:frequency"] = "4"}
  local s = game.create_surface("mappa", m)
  s.always_day = true; game.surfaces[1].always_day = true
  s.request_to_generate_chunks({0, 0}, 14); s.force_generate_chunk_requests()
  storage.t0 = game.tick; game.speed = 8
end)
script.on_nth_tick(120, V.keep)
script.on_event(defines.events.on_tick, function(e)
  local t = storage.t0 and e.tick - storage.t0
  if loaded or not t or t < 3600 or (t - 3600) % 60 ~= 0 then return end
  game.speed = 1
  local k = (t - 3600) / 60
  local v, p = VIEWS[math.floor(k / 2) + 1], game.players[1]
  if not v then if k == 2 * #VIEWS + 2 then helpers.write_file("bench-done.txt", "ok " .. #V.errors .. " " .. table.concat(V.errors, " | ")) end return end
  if k % 2 == 0 then p.teleport({v[3], v[4]}, v[2]); p.zoom = v[5] else game.auto_save("bench-" .. v[1]) end
end)
