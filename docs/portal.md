# Pagina sul portale dei mod (mods.factorio.com)

Testi pronti da incollare. Lo zip si crea con `tools/package.sh` (esce in `build/`).

- **File da caricare:** `build/industrial-reskin_<versione>.zip`
- **Miniatura:** è già nello zip (`thumbnail.png`); il portale la legge da lì.
- **Galleria:** le immagini in `docs/screenshots/`, a partire da `rocket-silo.jpg`.
- **Licenza:** MIT (file `LICENSE`).
- **Repository:** https://github.com/TheMeroving/factorio-mod
- **Categoria proposta:** Overhaul o Graphics (sceglierla fra quelle che il portale offre).
- **Tag proposti:** graphics, environment, trains, logistics, logistic network, circuit network, power, oil, fluids.

## Summary (campo corto)

Detailed industrial graphics at 64 px per tile for every buildable structure, rendered from original Blender
models. Peaceful game without enemies, played without a character.

## Description

```markdown
**Industrial Reskin** redraws Factorio in a detailed industrial style, inspired by Satisfactory.
It also makes the game peaceful and removes the character: you play as a free camera.

## Graphics

Every buildable structure of the base game has new graphics, rendered from original Blender models at
64 px per tile (the resolution of the game's HD sprites):

- Furnaces, assemblers, chemical plants, refineries, centrifuges and labs
- Belts, splitters, undergrounds, inserters and chests, plus a new 3x3 warehouse with 400 slots
- Pipes, pumps, tanks, boilers and steam engines, the nuclear reactor, heat exchangers and turbines
- Solar panels, accumulators and electric poles
- Roboports, robots, the rocket silo, the rocket and the landing pad
- Combinators and circuit connection boxes
- Trains on a monorail track: rails, signals, stops, locomotive and wagons
- Natural terrain, rocks, ore fields and trees; stone, concrete and refined concrete floors

Metal comes first (steel, iron, aluminium, chrome), with orange and white only as accents. Machines animate
while working and light up at night.

## Gameplay

- **No enemies:** biters, spawners and worms are not generated; military research and recipes are hidden.
- **No character:** the player uses the god controller. Building, crafting and blueprints still work.
- **Tidier power lines:** each electric pole shows a single wire; the other connections stay active.

## Compatibility

- Factorio 2.1, base game only. Space Age is an optional dependency but has not been tested yet.
- Other mods that replace the same graphics may conflict.
- A new game is recommended: adding it to an existing save has not been tested.
- Removing the mod from a save deletes any warehouses in it.

## Status

Early version (0.0.1). Bug reports are welcome on GitHub: https://github.com/TheMeroving/factorio-mod
```
