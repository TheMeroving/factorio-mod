-- Misura i due capi (posizione e direzione a 16 versi) di ogni pezzo di binario: servono a
-- tools/blender/metal_lotto4.py per disegnare la monorotaia. Risultato in script-output/rail-ends/.
script.on_event(defines.events.on_player_created, function()
  local s, out = game.surfaces[1], {}
  local tiles = {}
  for x = -20, 20 do for y = -20, 20 do tiles[#tiles + 1] = {name = "grass-1", position = {x, y}} end end
  s.set_tiles(tiles)
  for _, name in pairs({"straight-rail", "half-diagonal-rail", "curved-rail-a", "curved-rail-b"}) do
    out[name] = {}
    for key, d in pairs({north = 0, northeast = 2, east = 4, southeast = 6, south = 8, southwest = 10, west = 12, northwest = 14}) do
      for _, e in pairs(s.find_entities_filtered({area = {{-20, -20}, {20, 20}}})) do if e.type ~= "character" then e.destroy() end end
      local r = s.create_entity({name = name, position = {0, 0}, direction = d, force = "player"})
      if r then
        local ends = {}
        for _, k in pairs({defines.rail_direction.front, defines.rail_direction.back}) do
          local l = r.get_rail_end(k).location
          local o = r.get_rail_end(k).out_signal_location
          ends[#ends + 1] = {sx = o.position.x - r.position.x, sy = o.position.y - r.position.y, sd = o.direction, x = l.position.x - r.position.x, y = l.position.y - r.position.y, d = l.direction}
        end
        out[name][key] = {ends = ends, dir = r.direction, pos = r.position}
      end
    end
  end
  helpers.write_file("rail-ends/ends.json", helpers.table_to_json(out))
  helpers.write_file("rail-ends/report.txt", "ok\n")
  helpers.write_file("rail-ends/done.txt", "ok")
end)
