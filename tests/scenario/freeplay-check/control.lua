-- Scenario di prova: il freeplay standard piu un controllo a 3 secondi.
local handler = require("event_handler")
handler.add_lib(require("__base__/script/freeplay/freeplay"))
handler.add_lib(require("silo-script"))
handler.add_lib({
  events = {
    [defines.events.on_tick] = function()
      if game.tick ~= 180 then return end
      local p = game.get_player(1)
      local out = {}
      for k, v in pairs(defines.controllers) do if v == p.controller_type then out[#out+1] = "controller " .. k end end
      out[#out+1] = "personaggio " .. tostring(p.character ~= nil)
      out[#out+1] = "personaggi sulla mappa " .. #p.surface.find_entities_filtered({type = "character"})
      out[#out+1] = "relitto " .. #p.surface.find_entities_filtered({name = "crash-site-spaceship"})
      local inv = p.get_main_inventory()
      for _, s in pairs(inv and inv.get_contents() or {}) do out[#out+1] = "  " .. s.name .. " x" .. s.count end
      helpers.write_file("freeplay-check.txt", table.concat(out, "\n") .. "\n", false)
    end
  }
})
