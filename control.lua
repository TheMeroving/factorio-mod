-- Gameplay: controller god, spie di stato delle cabine elettriche.

local cabins = require("scripts/cabins")

local military_items = {
  ["pistol"] = true, ["submachine-gun"] = true, ["shotgun"] = true,
  ["firearm-magazine"] = true, ["piercing-rounds-magazine"] = true,
  ["shotgun-shell"] = true, ["light-armor"] = true,
}

-- Lo scenario freeplay crea il personaggio con un'intro, un relitto e un
-- kit iniziale con pistola: niente intro, niente relitto, kit senza armi.
local function configure_freeplay()
  local freeplay = remote.interfaces["freeplay"]
  if not freeplay then return end
  if freeplay["set_skip_intro"] then remote.call("freeplay", "set_skip_intro", true) end
  if freeplay["set_disable_crashsite"] then remote.call("freeplay", "set_disable_crashsite", true) end
  for _, kind in pairs({"created", "respawn"}) do
    local getter, setter = "get_" .. kind .. "_items", "set_" .. kind .. "_items"
    if freeplay[getter] and freeplay[setter] then
      local items = remote.call("freeplay", getter)
      for name in pairs(military_items) do items[name] = nil end
      remote.call("freeplay", setter, items)
    end
  end
end

-- Passa il giocatore al controller god (camera libera, nessun corpo) e
-- trasferisce nell'inventario del giocatore quello che aveva il personaggio.
local function to_god(player)
  if player.controller_type == defines.controllers.god then return end
  local character = player.character
  player.set_controller({type = defines.controllers.god})
  if character and character.valid then
    local from = character.get_main_inventory()
    local to = player.get_main_inventory()
    if from and to then
      for _, stack in pairs(from.get_contents()) do
        if not military_items[stack.name] then
          to.insert({name = stack.name, count = stack.count, quality = stack.quality})
        end
      end
    end
    character.destroy()
  end
  log("[industrial-reskin] controller god per " .. player.name)
end

script.on_init(function()
  configure_freeplay()
  for _, player in pairs(game.players) do to_god(player) end
  cabins.rebuild()
end)

-- Mod aggiunto o aggiornato in una partita esistente: si rifanno sensori e spie.
script.on_configuration_changed(function()
  cabins.rebuild()
end)

cabins.register()

script.on_event(defines.events.on_player_created, function(event)
  to_god(game.get_player(event.player_index))
end)

-- Se uno scenario fa rinascere il giocatore con un corpo, lo si riporta
-- al controller god.
script.on_event(defines.events.on_player_respawned, function(event)
  to_god(game.get_player(event.player_index))
end)
