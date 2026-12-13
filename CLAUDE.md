# Mod Factorio — grafica industriale (nome provvisorio: `industrial-reskin`)

## Obiettivo
Mod per Factorio 2.x che sostituisce la grafica delle entità con uno stile industriale
dettagliato "alla Satisfactory", calibrato per 64 px per tile, e rende il gioco pacifico
e senza personaggio. Piano completo in `docs/brief.md`.
Visione generale del progetto: https://claude.ai/artifact/4U2YsZ26zgt6VmG37jzkxi

## Guida di stile
Ogni entità e ogni suono seguono `docs/style-guide.md` (palette, materiali, forme, luce,
animazioni, suono) e devono superare i test di leggibilità della sezione 7. Riferimenti
visivi in `docs/reference/`.

## Vincoli
- Solo grafica originale generata dai nostri modelli Blender. Gli sprite vanilla si usano
  come riferimento (dimensioni, shift, numero di frame) ma non si copiano né si ridistribuiscono.
- Il mod deve caricarsi con il solo gioco base; Space Age è opzionale.
- Risoluzione: 64 px per tile con `scale = 0.5`, come gli sprite HR del gioco.
- Ombre in layer separati (`draw_as_shadow = true`), parti luminose con `draw_as_glow`.
- Stile: materiale dominante metallo (acciaio, ferro, alluminio, cromature), bianco e
  arancione solo come accenti mai predominanti; densità di dettaglio come il vanilla.
  Deve comunque leggersi a 64 px e su un display 1080p (l'utente gioca spesso con occhiali
  AR Full HD).

## Percorsi sul Mac (verificati il 2026-11-30)
- Gioco: Factorio **2.1.25** versione Steam (mac-arm64), solo `base`, Space Age non installato.
- Dati del gioco:
  `~/Library/Application Support/Steam/steamapps/common/Factorio/factorio.app/Contents/data/`
- Eseguibile: `.../factorio.app/Contents/MacOS/factorio` — lanciarlo da quella cartella: lì c'è
  `steam_appid.txt` (427520), così non si rilancia via Steam e Steam non chiede conferma
  degli argomenti (se sparisce dopo un aggiornamento, ricrearlo)
- Mod: `~/Library/Application Support/factorio/mods/` — il repository è collegato con un
  symlink `mods/industrial-reskin -> ~/src/factorio-mod`
- Dump dei prototipi: `script-output/data-raw-dump.json` (prodotto da `--dump-data`)
- Blender 5.3.0 (Homebrew): `/Applications/Blender.app/Contents/MacOS/Blender`, render
  headless con `-b -P script.py -- argomenti`. Motori disponibili: `BLENDER_EEVEE`,
  `CYCLES`, `BLENDER_WORKBENCH` (in 5.x non esiste più `BLENDER_EEVEE_NEXT`).
- Python per gli strumenti: `tools/.venv/bin/python` (Pillow, da `tools/requirements.txt`;
  ricreare con `python3 -m venv tools/.venv && tools/.venv/bin/pip install -r tools/requirements.txt`)
- Log: `~/Library/Application Support/factorio/factorio-current.log`
- Screenshot da script: `~/Library/Application Support/factorio/script-output/`

## Struttura del repository
```
info.json
data.lua                 # prototipi nuovi (se servono)
data-final-fixes.lua     # override grafici delle entità vanilla
control.lua              # gameplay: controller god, ecc.
graphics/entity/<nome>/  # sprite sheet generati (non modificare a mano)
tools/blender/           # script Python che generano modelli e render
tools/sheets/            # assemblaggio sprite sheet (PIL)
tests/scenario/          # scenario di test con screenshot automatici
docs/brief.md
docs/portal.md           # testi per mods.factorio.com
tools/package.sh         # crea lo zip per il portale in build/
```

## Ciclo di verifica (obbligatorio a ogni modifica)
1. Copia o collega il mod nella cartella mod.
2. `factorio --dump-data`: deve terminare senza errori; in caso contrario leggi
   `factorio-current.log` e correggi.
3. Lancia lo scenario di test, raccogli gli screenshot da `script-output/`, guardali e
   confrontali con gli sprite vanilla (allineamento, shift, ombre, frame).
4. Annota in `docs/brief.md` cosa è stato verificato.

## Regole di lavoro
- Chiedi prima di cancellare file o cartelle fuori dal repository.
- Gli sprite in `graphics/` si rigenerano dagli script, non si ritoccano a mano.
- Commit piccoli e frequenti, un'entità alla volta.
- Se una cosa non si può fare con l'API dei mod, scrivilo e proponi un'alternativa,
  invece di forzare soluzioni fragili.
