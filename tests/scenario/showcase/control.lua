-- Scenario vetrina (Gioca > Scenari > showcase): tutta la grafica del mod in funzione, vedi vetrina.lua.
local V = require("vetrina")
script.on_event(defines.events.on_player_created, function(e) V.start(game.get_player(e.player_index)) end)
script.on_event(defines.events.on_gui_click, V.on_click)
script.on_nth_tick(120, V.keep)
