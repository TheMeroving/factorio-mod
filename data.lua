-- Prototipi nuovi del mod.

---------------------------------------------------------------------------
-- Magazzino (decisione del 2026-12-04): contenitore 3x3 da 400 slot, ricetta in acciaio,
-- sbloccato dalla ricerca sull'acciaio. Parte da una copia della cassa d'acciaio
-- (suoni, resistenze, segnale degli slot vuoti); la grafica nostra arriva in
-- data-final-fixes.lua come per le casse.
---------------------------------------------------------------------------
local base = data.raw["container"]["steel-chest"]
local warehouse = table.deepcopy(base)
warehouse.name = "warehouse"
warehouse.minable = {mining_time = 1, result = "warehouse"}
warehouse.max_health = 1000
warehouse.corpse = "big-remnants"
warehouse.dying_explosion = "medium-explosion"
warehouse.collision_box = {{-1.35, -1.35}, {1.35, 1.35}}
warehouse.selection_box = {{-1.5, -1.5}, {1.5, 1.5}}
warehouse.inventory_size = 400
warehouse.fast_replaceable_group = nil
warehouse.water_reflection = nil
warehouse.icon_draw_specification = {scale = 1.5}
-- Niente rete dei circuiti per ora: il connettore della cassa e pensato per 1x1.
warehouse.circuit_connector = nil
warehouse.circuit_wire_max_distance = nil
warehouse.damaged_trigger_effect = nil

data:extend({
  warehouse,
  {
    type = "item",
    name = "warehouse",
    icon = base.icon,
    icon_size = base.icon_size,
    subgroup = "storage",
    order = "a[items]-d[warehouse]",
    place_result = "warehouse",
    stack_size = 10,
    inventory_move_sound = data.raw["item"]["steel-chest"].inventory_move_sound,
    pick_sound = data.raw["item"]["steel-chest"].pick_sound,
    drop_sound = data.raw["item"]["steel-chest"].drop_sound,
  },
  {
    type = "recipe",
    name = "warehouse",
    enabled = false,
    energy_required = 5,
    ingredients = {
      {type = "item", name = "steel-plate", amount = 40},
      {type = "item", name = "stone-brick", amount = 20},
      {type = "item", name = "iron-gear-wheel", amount = 10},
    },
    results = {{type = "item", name = "warehouse", amount = 1}},
  },
})

table.insert(data.raw["technology"]["steel-processing"].effects,
  {type = "unlock-recipe", recipe = "warehouse"})
