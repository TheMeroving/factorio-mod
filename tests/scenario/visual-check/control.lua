-- Scenario di prova visiva: piazza le entita, le fa lavorare e scatta screenshot
-- in script-output/visual-check/. Scrive visual-check/done.txt alla fine.

local CENTER = {x = 0.5, y = 2}

local function setup(surface)
  surface.always_day = false
  surface.freeze_daytime = true
  surface.daytime = 0
  local area = {{-20, -15}, {20, 15}}
  for _, e in pairs(surface.find_entities_filtered({area = area})) do
    if e.type ~= "character" then e.destroy() end
  end
  local tiles = {}
  for x = -20, 20 do for y = -15, 15 do tiles[#tiles + 1] = {name = "landfill", position = {x, y}} end end
  surface.set_tiles(tiles)

  local force = game.forces.player
  local eei = surface.create_entity({name = "electric-energy-interface", position = {-9, 0}, force = force})
  eei.power_production = 1e9
  eei.electric_buffer_size = 1e9
  -- tre assembler al lavoro, uno spento a destra
  local positions = {{-4.5, -0.5}, {-0.5, -0.5}, {3.5, -0.5}}
  for i, p in pairs(positions) do
    local am = surface.create_entity({name = "assembling-machine-1", position = p, force = force})
    am.set_recipe("iron-gear-wheel")
    am.insert({name = "iron-plate", count = 200})
  end
  for x = -8, 2, 4 do
    surface.create_entity({name = "small-electric-pole", position = {x + 0.5, 1.5}, force = force})
  end
  surface.create_entity({name = "assembling-machine-1", position = {8.5, -0.5}, force = force})
  -- fornaci: tre accese (carbone + minerale), una spenta
  for i, x in pairs({-7, -4, -1, 3}) do
    local f = surface.create_entity({name = "stone-furnace", position = {x, 7}, force = force})
    if i <= 3 then
      f.insert({name = "coal", count = 50})
      f.insert({name = "iron-ore", count = 50})
    end
  end
  -- contesto vanilla: cassa, inserter, nastro
  surface.create_entity({name = "iron-chest", position = {-4.5, 3.5}, force = force})
  surface.create_entity({name = "inserter", position = {-3.5, 3.5}, force = force, direction = defines.direction.east})
  for x = -2, 6 do
    surface.create_entity({name = "transport-belt", position = {x + 0.5, 3.5}, force = force, direction = defines.direction.east})
  end
end

local function shot(name, zoom, daytime, tick)
  game.take_screenshot({
    surface = game.surfaces[1], position = CENTER, resolution = {x = 1600, y = 900},
    zoom = zoom, daytime = daytime, path = "visual-check/" .. name .. ".png",
    show_entity_info = false, anti_alias = false, force_render = true,
  })
end

script.on_event(defines.events.on_player_created, function(e)
  setup(game.surfaces[1])
  storage.start = game.tick
end)

script.on_event(defines.events.on_tick, function()
  if not storage.start then return end
  local t = game.tick - storage.start
  if t == 300 then shot("day-zoom2-a", 2, 0) end
  if t == 304 then shot("day-zoom2-b", 2, 0) end
  if t == 308 then shot("day-zoom2-c", 2, 0) end
  if t == 322 then shot("day-zoom1", 1, 0) end
  if t == 324 then shot("night-zoom2", 2, 0.5) end
  if t == 340 then helpers.write_file("visual-check/done.txt", "ok") end
end)
