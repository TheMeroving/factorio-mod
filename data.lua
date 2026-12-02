-- Prototipi nuovi del mod (cabine, cavi interrati, ecc.).

-- Sensore nascosto della spia di stato delle cabine (docs/rete-elettrica.md, opzione
-- di riserva): consuma 1 kW dalla rete; dal livello del suo serbatoio lo script capisce
-- se la cabina riceve energia (pieno), se l'energia scarseggia (a meta) o se manca (vuoto).
-- Le statistiche della rete non bastano: una rete con sorgente ma senza consumatori
-- risulta a zero come una senza corrente (verificato con tests/scenario/power-check).
data:extend({
  {
    type = "electric-energy-interface",
    name = "ir-pole-sensor",
    icon = "__core__/graphics/empty.png",
    icon_size = 1,
    flags = {"not-on-map", "not-blueprintable", "not-deconstructable", "placeable-off-grid",
             "not-flammable", "no-copy-paste", "not-selectable-in-game", "not-upgradable"},
    hidden = true,
    selectable_in_game = false,
    collision_box = {{-0.01, -0.01}, {0.01, 0.01}},
    collision_mask = {layers = {}},
    max_health = 1,
    energy_source = {
      type = "electric",
      usage_priority = "secondary-input",
      buffer_capacity = "1kJ",
      input_flow_limit = "2kW",
    },
    energy_usage = "1kW",
    picture = {filename = "__core__/graphics/empty.png", width = 1, height = 1},
  },
})
