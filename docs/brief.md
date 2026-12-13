# Brief — mod grafico Factorio (binario A)

## Perché
Prima priorità dell'utente: giocare a Factorio con grafica e UI migliori. Il mod serve anche
da laboratorio per le meccaniche del futuro gioco proprio. I modelli Blender prodotti qui
verranno riusati in 3D nel gioco.

## Fase 0 — Preparazione
- Crea `info.json` (factorio_version 2.0, dipendenza da `base`) e i file Lua vuoti.
- Verifica i percorsi del Mac in `CLAUDE.md` e il funzionamento di `--dump-data`.
- **Fatto quando:** il mod vuoto compare nel gioco e `--dump-data` passa.
- **Verificato (2026-11-30):** gioco installato 2.1.25, quindi `factorio_version` è "2.1"
  (non 2.0). Mod collegato via symlink e abilitato in `mod-list.json`; `--dump-data` termina
  con codice 0 e il log mostra il caricamento di `data.lua` e `data-final-fixes.lua` del mod.
  Da confermare a vista: il mod nell'elenco Mod del menu del gioco.

## Fase 1 — Gameplay base
- **Niente nemici:** in `data-final-fixes.lua` togli `autoplace` a `unit-spawner` e alle
  torrette nemiche; nascondi ricerche e oggetti militari (armi, munizioni, torrette, muri).
- **Niente personaggio:** in `control.lua`, su `on_player_created`, passa il giocatore al
  controller `god`. Verifica e documenta:
  - si apre l'inventario con E e si piazzano gli edifici?
  - funziona il crafting manuale?
  - funziona l'estrazione manuale (tasto destro su minerali e alberi)?
  - funzionano blueprint, copia e incolla, pianificatore di demolizione e annulla?
- **Fatto quando:** nuova partita senza nemici, camera libera senza corpo, e un resoconto
  scritto di cosa funziona e cosa no nel controller god.

### Resoconto Fase 1 (2026-11-30)
**Nemici e oggetti militari** (`data-final-fixes.lua`, controllato con `--dump-data`):
- Tolto `autoplace` a 2 nidi e 4 vermi: 0 entità nemiche su una mappa nuova.
- Nascoste 37 ricette militari e 64 ricerche rimaste senza ricompense (danni, cadenza di
  fuoco, torrette, muri, cancelli, mine, robot da combattimento, artiglieria, fiala militare).
- La fiala militare è tolta dai costi di tutte le ricerche; le ricerche nascoste sono
  sostituite nei prerequisiti dai loro prerequisiti, quindi l'albero resta collegato.
- Un oggetto militare resta disponibile se serve a una ricetta civile: granata (esplosivi
  da scogliera), lanciarazzi (spidertron), torretta laser (difesa laser personale). Per
  questo `military-2`, `rocketry` e `laser` restano visibili.
- Non toccati, da decidere: armature ed equipaggiamenti (senza personaggio non si
  indossano), carro armato, radar. Lo slider "basi nemiche" nella creazione della mappa
  resta visibile ma non genera più niente.

**Controller god** (`control.lua`). Lo scenario freeplay viene configurato per saltare
l'intro e il relitto e togliere pistola e munizioni dal kit iniziale; al primo ingresso il
giocatore passa al controller god e riceve gli oggetti che aveva il personaggio.
Provato in partita con gli scenari `tests/scenario/god-check` e `freeplay-check` (collegati
con symlink in `~/Library/Application Support/factorio/scenarios/`, avvio con
`factorio --load-scenario <nome>`):

| Funzione | Esito | Come |
| --- | --- | --- |
| Nessun corpo, nessun personaggio sulla mappa | ✅ | API e freeplay |
| Inventario (80 caselle) | ✅ | API |
| Piazzare edifici dal cursore | ✅ | API (`build_from_cursor`) |
| Crafting manuale | ✅ | 2 ingranaggi prodotti in 2 s |
| Estrarre una roccia | ✅ | API (`mine_entity`) |
| Estrarre un minerale | ❓ | `mine_entity` restituisce false: da provare col tasto destro |
| Blueprint, demolizione, annulla | ✅ parziale | gli strumenti esistono e si tengono nel cursore |
| Freeplay: niente relitto, kit senza armi | ✅ | freeplay-check |

**Da provare a mano:** apertura dell'inventario con E, tasto destro su minerali e alberi,
uso reale di blueprint, copia e incolla, demolizione e annulla.

Nota di avvio: lanciando l'eseguibile fuori da Steam, Steam lo riavvia da sé mantenendo gli
argomenti; il primo processo termina subito, quindi gli script di prova devono aspettare
il file di output, non il processo.

## Fase 1b — Rete elettrica: pali sci-fi
**Decisione del 2026-12-03, in [`docs/rete-elettrica.md`](rete-elettrica.md):** logica, fili e
anteprima del filo vanilla; solo restyling moderno e sci-fi di palo piccolo, palo medio,
palo grande e sottostazione. Le due proposte precedenti (lotti con cavi interrati; cabine
senza fili con spia di stato) sono state abbandonate: il documento spiega perché.

## Fase 2 — Pipeline Blender
- Script Python headless (`blender -b -P ...`) che generano i modelli in modo procedurale.
- **Stile:** vernice arancione e grigio chiaro con leggera usura, acciaio, gomma scura,
  strisce di pericolo giallo-nere, griglie con poche lamelle larghe, ventole a quattro pale.
  Dettagli grandi; niente linee sottili che spariscono a 64 px.
- **Camera:** ortografica, angolazione e luce ricavate confrontando i render con gli sprite
  vanilla della stessa entità (stessa posizione apparente del basamento e altezza percepita).
- **Passate di render:** colore (sfondo trasparente), ombra separata, glow per le parti
  luminose.
- **Assemblaggio:** script PIL che compone i frame in sprite sheet con `line_length` e
  dimensioni coerenti con i prototipi; un file JSON per entità con width, height, shift,
  frame_count, line_length, letto dal Lua o usato per generarlo.
- **Fatto quando:** un comando unico rigenera modelli, render e sprite sheet di un'entità.

### Taratura della camera (2026-11-30)
Rig comune in `tools/blender/camera_rig.py`; prova in `tools/blender/calibrate.py` con
confronto `tools/sheets/compare_calibration.py` (output in `build/calibration/`).
- **Unità:** 1 unità Blender = 1 casella; entità centrata nell'origine, terreno a z = 0;
  64 px per casella, sprite usati con `scale = 0.5`.
- **Camera:** ortografica da sud, **45°** sull'orizzonte, modello in proporzioni reali.
  Misura: il coperchio rotondo del serbatoio vanilla appare largo 171 px e profondo
  ~120 px, rapporto 0,70 ± 0,03 → 43–47°; i render a 40° e 50° si scostano a vista.
  Le fonti della community indicano lo stesso valore (alcune entità vanilla sembrano più
  vicine a 50–53°: da ricontrollare entità per entità).
- **Griglia:** sullo schermo la griglia è quadrata, ma a 45° una profondità di 1 casella
  appare di 0,71 caselle: il modello riempie la casella con profondità più altezza. Per
  un'impronta che riempie la casella da sola si può usare `DEPTH_STRETCH = 1,41`.
- **Posizione verticale:** come nel vanilla, la sagoma intera (profondità più altezza)
  è centrata sulla casella: il punto a metà altezza del corpo cade sul centro
  dell'entità (`body_height` in `camera_rig.setup`). Sul serbatoio sposta la sagoma di
  0,52 caselle verso il basso e la allinea a quella vanilla.
- **Sole:** da ovest, 20° verso nord, elevazione 38°. Tarato confrontando la passata
  d'ombra di un serbatoio con le misure vanilla: riquadro dell'ombra (-1,30, -0,42) →
  (3,09, 1,94) caselle contro (-1,34, -0,50) → (3,20, 1,89) del vanilla, che include
  anche i tubi.
- **Motori:** EEVEE per le prove rapide, Cycles su GPU Metal per i render finali e per
  le passate.

### Passate di render (2026-11-30)
`tools/blender/passes.py` produce per ogni frame tre PNG; `tools/sheets/sprite_crop.py`
li ritaglia (riquadro comune a tutti i frame di un layer) e calcola width, height e
shift. Prova: `tools/blender/test_passes.py` (output in `build/passes/`).
- **color:** entità su sfondo trasparente. Le parti emissive restano accese al 25%.
- **shadow:** catcher d'ombra Cycles sul terreno, entità invisibile alla camera ma che
  proietta ombra, luce ambiente spenta. Il ritaglio tiene solo l'alpha (nero) e azzera
  il rumore sotto alpha 16.
- **glow:** solo i materiali con la proprietà `glow = True` (`make_glow_material`), il
  resto dell'entità fa da maschera (holdout), luci spente. Layer `draw_as_glow` con
  `blend_mode = "additive"`. Con emissione 1 e colore lineare il glow esce col colore
  esatto (prova: `#47c8ff` → (71, 200, 255)).
- **Da rivedere:** l'arancione della vernice esce più chiaro di `#e8771e` con la luce
  attuale; da tarare sul primo modello vero.

## Fase 3 — Le prime quattro entità (in quest'ordine)
1. **assembling-machine-1** — animazione di lavoro (ventole che girano, pressa che sale e
   scende), ciclo di 16 frame. Sfrutta le simmetrie: 4 pale, quindi 90° per ciclo.
2. **stone-furnace** — fiamma come `working_visualisations` con glow.
3. **inserter** — non è un'animazione a frame: servono `platform_picture` (4 direzioni),
   `hand_base_picture`, `hand_open_picture`, `hand_closed_picture` e le rispettive ombre.
   Braccio più spesso del 30–40% rispetto al naturale, per leggibilità.
4. **transport-belt** — `belt_animation_set`: è il più complesso (dritti, curve, ingressi e
   uscite); va lasciato per ultimo.
- **Fatto quando:** le quattro entità usano solo grafica nostra e passano il ciclo di verifica.

### assembling-machine-1, versione 1 (2026-11-30)
Comando unico: `tools/build_entity.sh assembling-machine-1` (con `--preview` un solo
frame e l'anteprima in `build/`). Modello in
`tools/blender/entities/assembling_machine_1.py`, palette e materiali in
`tools/blender/style.py`, sheet e `sprites.lua` da `tools/sheets/build_sheet.py`,
collegamento in `data-final-fixes.lua` (sezione 4).
- **Modello:** basamento in metallo scuro con banda di pericolo, corpo arancione alto
  1,45 caselle con montanti d'acciaio, faccia sud con pannello HMI e griglia a 4
  lamelle, piattaforma grigia con due ventole a 4 pale, pressa con testa a strisce,
  torretta di stato verde. Prima versione con tetto tutto grigio scartata: la macchina
  sembrava bianca e l'arancione identitario si perdeva.
- **Animazione:** 32 frame; ventole con 2 giri completi per ciclo (22,5° per frame, circa
  1 giro al secondo) in versi opposti, pale grigio chiaro larghe 0,16 con la punta gialla
  su una pala sola; pressa con moto a coseno, un colpo per ciclo. `animation_speed` =
  frame/64, cioè lo stesso ritmo del vanilla (un ciclo ogni 128 tick alla velocità della
  macchina 1). La prima versione (16 frame, 90° per ciclo, pale d'acciaio) era lenta,
  scattosa e poco visibile: segnalato dall'utente il 2026-11-30.
- **Prestazioni:** sheet colore 1520×780 (4,7 MB in memoria grafica) contro 5,8 MB del
  vanilla (64 frame più base); 2 layer per macchina più il glow quando lavora, contro 3.
- **Layer:** colore 190×195 px, 32 frame su 4 righe; ombra 269×157 statica
  (`repeat_count = 32`); glow 45×63 (schermo e torretta) in `working_visualisations`
  con `fadeout`, quindi acceso solo mentre la macchina lavora.
- **Render:** 32 frame più ombra e glow in circa 25 s (Cycles, GPU M4).
- **Verifica in gioco** (scenario `tests/scenario/visual-check`, screenshot in
  `script-output/visual-check/`): `--dump-data` passa; in partita la sagoma occupa la
  casella 3×3 come il vanilla; ventole e pressa avanzano tra uno scatto e l'altro e si
  fermano quando la macchina è piena; di notte restano accesi solo schermo e torretta
  delle macchine al lavoro; a zoom normale (32 px/casella) ventole e pressa si leggono.
- **Da fare:** colore della torretta legato allo stato (giallo/rosso, `status_colors`,
  domanda aperta); ombra delle parti mobili (ora statica); icona dell'oggetto; test di
  leggibilità 2 e 3 (silhouette e bianco e nero) non ancora fatti.

### stone-furnace, versione 1 (2026-11-30)
Comando: `tools/build_entity.sh stone-furnace`. Modello in
`tools/blender/entities/stone_furnace.py`.
- **Modello:** basamento scuro, corpo in blocchi refrattari di cemento (materiale
  `refractory`, blocchi 0,32×0,16 con giunti), fasce d'acciaio arancioni in basso e in
  alto, cornice arancione della bocca, copertura grigio chiaro, camino d'acciaio a
  nord-est con fascia arancione (silhouette). Prima prova con copertura e giunti scuri
  scartata: la fornace sembrava nera.
- **Fiamma:** materiale `fire` solo glow (`glow_only`: non compare nella passata colore e
  non fa ombra, quindi a fornace spenta la bocca è scura); rumore 4D che percorre un
  cerchio, 16 frame in ciclo chiuso, da `#ff6a10` al giallo; un piano verticale nella
  bocca più un letto di braci orizzontale, che a 45° è la parte più visibile. Prima prova
  con bocca profonda 0,38: della fiamma si vedeva una riga.
- **Layer:** colore 123×157 statico, ombra 191×96, glow 45×22 a 16 frame
  (`animation_speed = 0.5`, effetto `flicker`), luce sul terreno 281×281 generata
  (`draw_as_light`, sfumatura radiale, niente sprite vanilla).
- **Fumo:** spostato alla bocca del nostro camino, (0,42, -1,22); non ancora verificato a
  vista.
- **Verifica in gioco:** tre fornaci accese e una spenta nello scenario `visual-check`:
  fuoco solo nelle accese, luce arancione sul terreno di notte, sagoma dentro la casella
  2×2.

### inserter, versione 1 (2026-12-01)
Comando: `tools/build_entity.sh inserter`. Modello in `tools/blender/entities/inserter.py`.
Entità a pezzi: `frames.json` ha `parts`, e `build_sheet.py` genera un sheet per pezzo
(`sprites.lua` = `{platform = {...}, hand_base = {...}, ...}`).
- **Base** (`platform_picture`, foglio a 4 direzioni, colore + ombra, 64 px/casella):
  piastra scura, piatto girevole arancione, disco d'acciaio, lingua a strisce sul lato di
  presa. **Attenzione:** nel frame della direzione nord (presa a nord) la lingua va messa a
  sud del modello; verificato in gioco leggendo `pickup_position` delle 4 direzioni (prima
  prova con la lingua a nord: compariva dal lato di rilascio).
- **Braccio e pinza** (`hand_base`, `hand_open`, `hand_closed`): vista dall'alto, 128
  px/casella, `scale = 0.25`, tele intere senza ritaglio (i giunti stanno ai bordi come nel
  vanilla) ma larghe il 35% in più: 44×136 e 84×164 px. Arancioni con giunti d'acciaio,
  finestra scura sull'avambraccio, dita d'acciaio con punta gialla. Ombre = sagoma nera del
  colore (`shadow_from_color`), lo spostamento lo fa il gioco.
- **Aggancio dei pezzi** (misurato in gioco sostituendo braccio e pinza con sprite
  marcatori colorati): il bordo inferiore della tela del braccio sta sul centro della base,
  il bordo superiore sul gomito; la tela della pinza va dal gomito (bordo inferiore) alla
  punta (bordo superiore); il gioco allunga le tele per coprire le distanze. Quindi barre
  da bordo a bordo, spalla centrata sul bordo inferiore, gomito diviso in due mezzi dischi
  centrati sui bordi che si uniscono. La prima versione aveva i giunti 17-22 px dentro le
  tele: braccio fuori centro rispetto alla base e gomito spezzato (segnalato dall'utente).
- **Perno del braccio e base** (2026-12-04, segnalato dall'utente: il braccio non partiva dal
  centro della base): misurato in gioco con marcatori su inserter in moto, il perno sta a
  (−0,01, +0,02) caselle dal centro dell'entità in tutte le direzioni. Il disco girevole
  della base cadeva a −0,12 (7-8 px più in alto) per via di `body_height = 0,2`; ora
  `body_height = 0,57` mette la cima del disco a +0,01. Verificato su 12 pose in moto: la
  spalla del braccio cade sempre al centro del disco.
- **Verifica in gioco:** 4 inserter con cassa piena sul lato di presa e cassa vuota sul lato
  di rilascio; sequenza di 60 scatti ogni 2 tick, confrontando solo l'area di ciascun
  inserter: il braccio si muove in 59 intervalli su 59 in tutte e 4 le direzioni.
  **Errore di verifica corretto:** nella prima prova i pali stavano a 3 caselle dagli
  inserter (il palo piccolo alimenta fino a 2,5) e gli inserter erano fermi; le differenze
  tra gli scatti venivano da fumo e icone, perché confrontavo l'immagine intera.

### Scenario vetrina (2026-12-01)
`tests/scenario/showcase`, collegato in `~/Library/Application Support/factorio/scenarios/`:
dal menu del gioco Gioca > Scenari > showcase, oppure `factorio --load-scenario showcase`.
Quattro file minerale+carbone → fornace → assembler (ingranaggi) → uscita, una fila con
assembler alimentato direttamente con piastre, un nastro con inserter alle estremità; casse
infinite in ingresso e in uscita, ciclo giorno/notte normale, pavimento in cemento.
Autocontrollo 10 s dopo la costruzione (`script-output/showcase-status.txt` e
`showcase-check.png`): fornaci al lavoro, 12 inserter su 16 al lavoro, assembler a
intermittenza perché un inserter solo non tiene il loro ritmo.
**Attenzione:** `on_nth_tick(n)` scatta anche al tick 0, prima di qualunque simulazione;
per un controllo "dopo N secondi" si usa il tick di costruzione salvato in `storage`.

### transport-belt, versione 1 (2026-12-01)
Comando: `tools/build_entity.sh transport-belt` (320 render in ~3,5 min; con `--icon-only`
nello script Blender rigenera solo l'icona). Modello in
`tools/blender/entities/transport_belt.py`.
- **Foglio:** come il vanilla, 2048×2560: 20 righe (varianti) × 16 frame da 128×128 px
  (2×2 caselle centrate sul nastro), `direction_count = 20`. Ordine delle righe: dritti
  E, O, N, S (direzione di marcia); curve east_to_north, north_to_east, west_to_north,
  north_to_west, south_to_east, east_to_south, south_to_west, west_to_south; capi
  starting/ending per sud, ovest, nord, est. **Nelle curve "X_to_Y" X e Y sono lati**:
  il nastro entra dal lato X ed esce dal lato Y (non "va verso X, poi verso Y").
  **Errore corretto:** la prima versione leggeva i nomi come direzioni di marcia e tutte
  e 8 le curve collegavano i bordi sbagliati (segnalato dall'utente: gli angoli del
  rettangolo di prova erano tutti errati; io avevo controllato a vista solo l'immagine
  intera e un anello solo). Ora un controllo automatico confronta i bordi toccati da ogni
  riga con il foglio vanilla e la posizione dei capi, e lo scenario `visual-check` ha due
  anelli (orario e antiorario) per vedere tutte le 8 curve in gioco. I capi "starting_X"/"ending_X" stanno nella casella accanto al
  nastro dal lato X, vicino al bordo in comune.
- **Ciclo:** il nastro giallo avanza di 0,03125 caselle/tick e l'animazione di 1 frame per
  tick (`animation_speed_coefficient = 32`): 16 frame = 0,5 caselle, quindi nervature e
  frecce si ripetono ogni 0,5 caselle. Le curve sono trattate come lunghe 1 casella per
  restare continue ai giunti.
- **Modello:** gomma scura con nervature ogni 0,125 caselle, freccia gialla ogni 0,5
  (verso di marcia e colore del livello), binari d'acciaio con bordo superiore giallo,
  rullo di gomma sui capi. Piatto: `DEPTH_STRETCH = √2`, una casella = 64×64 px.
- **Verifica in gioco** (`visual-check`, 60 scatti consecutivi): frecce nel verso giusto
  nelle 4 direzioni, le 8 curve raccordate ai dritti nei due anelli, capi con rullo; il disegno scorre di 2 px per
  tick e le piastre di 2 px per tick (misurati su 20 tick): nessuno slittamento.
- **Restano vanilla:** nastri sotterranei e splitter (hanno un loro set di animazione), il
  lettore di circuito.
- **Icona** del nastro e scheda **Logistica** del menu con l'icona del nastro.

### underground-belt, versione 1 (2026-12-04)
Comando: `tools/build_entity.sh underground-belt`; modello in
`tools/blender/entities/underground_belt.py`; foglio a griglia assemblato da
`build_sheet.py` (`grid`); collegamento in `data-final-fixes.lua`.
- **Nastro:** è già il nostro (stesso set di animazione del transport-belt). Si rifà solo il
  cofano del tunnel (`structure`): foglio 768×768 come il vanilla, riquadri 192×192 (3×3
  caselle), righe uscita / ingresso / uscita e ingresso con carico laterale, colonne
  N, E, S, O; ombra in un foglio a parte. `back_patch` e `front_patch` vanilla tolti.
- **Quale riquadro usa il gioco** (misurato con un foglio di prova etichettato, scenario
  `tests/scenario/underground-check`): ingresso = riga IN, colonna = direzione di marcia;
  uscita = riga OUT, colonna = direzione **opposta** a quella di marcia. Quindi la colonna è
  sempre il lato del tunnel. **Prima versione sbagliata:** l'uscita aveva il cofano dal lato
  opposto, cioè era disegnata come un ingresso.
- **Modello** (proposta B "cassone", scelta dall'utente fra tre provate in gioco: A portale
  con terrapieno, B cassone con freccia, C botola; la prima versione a cuneo con frecce
  piccole era "non comprensibile"): scatola bassa in metallo scuro sul lato del tunnel,
  coperchio d'acciaio, bocca bordata a strisce di pericolo, interno nero, una freccia gialla
  grande sul coperchio (uscita: verso la bocca; ingresso: verso il tunnel). La freccia è un
  solo poligono (asta + punta): con due bracci separati la cuspide non combaciava
  (segnalato dall'utente).
- **Difetto corretto in `electric_common.box`:** `transform_apply` con i valori predefiniti
  incorporava anche la posizione nella geometria, quindi le rotazioni giravano attorno
  all'origine del modello; ora si applica solo la scala. I pali già fatti non cambiano
  (verificato pixel per pixel sul palo piccolo).
- **Verifica:** 4 linee nastro → ingresso → 3 caselle → uscita → nastro, una per direzione:
  12 piastre passano in ognuna; cofani sul lato del tunnel in tutte le direzioni.
- **Da rivedere:** righe con carico laterale uguali alle normali.

### splitter, versione 1 (2026-12-04)
Comando: `tools/build_entity.sh splitter` (4 direzioni × 32 frame); modello in
`tools/blender/entities/splitter.py`; collegamento in `data-final-fixes.lua`.
- **Nastro:** è già il nostro (stesso set di animazione). Si rifà la struttura
  (`structure`, una animazione per direzione, ombra statica ripetuta); `structure_patch`
  vuoto in tutte le direzioni.
- **Modello:** portale basso a cavallo dei due nastri: piloni laterali scuri, divisore
  centrale a cuneo con strisce di pericolo fra i nastri, carter scuro con bordo a strisce
  sul lato d'ingresso, due rulli d'acciaio con 4 razze gialle che girano in versi opposti
  (90° su 32 frame, ciclo chiuso). Piatto come il nastro (profondità × √2, piede a terra).
- **Verifica** (scenario `tests/scenario/splitter-check`, una linea per direzione con le
  piastre solo sulla corsia sinistra): le piastre si dividono sui due nastri d'uscita
  (12 e 13 in ogni direzione); primi piani `nord/est/sud/ovest.png`; rulli in movimento in
  23 intervalli su 23 della sequenza.
- **Animazione:** come nel vanilla la struttura avanza solo mentre passano oggetti e si ferma
  10 tick dopo (`structure_animation_movement_cooldown`): rulli fermi su nastro vuoto è
  voluto (l'utente ha scelto di tenerlo così, 2026-12-04).

### Casse come moduli di stoccaggio, versione 1 (2026-12-04)
Decisione dell'utente ("via di mezzo"): le tre casse restano, con la stessa capacità del
vanilla (legno 16, ferro 32, acciaio 48 slot), ridisegnate come moduli di stoccaggio 1×1;
in più arriverà un **magazzino**, entità nuova più grande (dimensioni, capacità, ricetta e
sblocco da decidere).
Comandi: `tools/build_entity.sh wooden-chest` (e `iron-chest`, `steel-chest`); modello comune
in `tools/blender/storage_common.py`; collegamento in `data-final-fixes.lua` (`picture` con
colore e ombra, icone nella sezione 5).
- **Modello:** zoccolo scuro e corpo 0,8 × 0,72 × 0,56 caselle; tre toni distinguibili anche
  in bianco e nero: legno = chiaro (grigio, coperchio chiaro, targhetta gialla), ferro =
  medio (acciaio verniciato opaco, coperchio chiaro con bordino scuro, costole e maniglia),
  acciaio = scuro (metallo scuro, montanti d'acciaio agli angoli, fascia a strisce di
  pericolo). Il ferro in acciaio metallico era troppo scuro, quasi uguale all'acciaio.
- **Verifica** (scenario `tests/scenario/chest-check`): le tre affiancate, un blocco 3×3
  misto e una linea nastro → inserter → cassa → inserter → cassa per ciascuna. Slot 16/32/48;
  le piastre arrivano alla seconda cassa (8 su 8 in tutte e tre); moduli centrati sulla
  casella, ombre verso destra come il resto, si distinguono anche accostati.
- **Cassa infinita** (solo editor e scenari, la vetrina la usa come sorgente e scarico):
  variante `infinity` dello stesso modulo, corpo scuro con coperchio e fascia azzurri (hmi).
  Aggiunta su segnalazione dell'utente (nella vetrina vedeva ancora le casse vanilla viola);
  verificata nella vetrina.

### Magazzino, versione 1 (2026-12-05)
Entità nuova del mod (`data.lua`): contenitore `warehouse` 3×3 da **400 slot**, copia della
cassa d'acciaio (suoni, resistenze) con 1000 di salute; ricetta 40 acciaio + 20 mattoni +
10 ingranaggi (5 s), sbloccata da **Lavorazione dell'acciaio**; nomi in `locale/en` e
`locale/it` ("Magazzino"). Dal 2026-12-08 si collega alla rete dei circuiti come le casse.
Comando: `tools/build_entity.sh warehouse`; modello in `tools/blender/entities/warehouse.py`:
basamento di cemento, capannone scuro con montanti d'acciaio, tetto chiaro nervato con due
sfiati, portone a serranda con cornice a strisce, pannello azzurro.
- **Verifica** (scenario `tests/scenario/chest-check`, linea nastro → inserter → magazzino →
  inserter → cassa d'acciaio): 400 slot, le piastre arrivano alla cassa (8 su 8); il
  capannone sta nelle sue 3×3 caselle, ombra verso destra come il resto.

### Trivelle, versione 1 (2026-12-05)
Comandi: `tools/build_entity.sh electric-mining-drill` e `burner-mining-drill` (4 direzioni ×
32 frame; la trivella a combustibile anche specchiata); modelli in
`tools/blender/entities/electric_mining_drill.py` e `burner_mining_drill.py`, coclea comune
in `electric_common.auger`; collegamento in `data-final-fixes.lua`.
- **Modello:** torre di perforazione a quattro gambe arancio con controventi scuri e testa in
  cima, asta che scende fino a una coclea d'acciaio che gira in un pozzo bordato a strisce
  (giro completo su 32 frame); scivolo d'uscita con bocca a strisce sul lato di
  `vector_to_place_result`. Elettrica 3×3: carter basso del motore dietro con pannello
  azzurro. A combustibile 2×2: focolare di blocchi refrattari con fessura arancio e camino;
  il fumo esce dal camino (`smoke.<dir>_position` dal modello).
- **Prima versione scartata** (utente): corona piatta a 4 bracci, "sembra un'elica"; voleva
  una torre.
- **Grafica vanilla sostituita per intero:** `graphics_set` (e `wet_mining_graphics_set`,
  `graphics_set_flipped`) con la sola animazione, senza testa mobile, polvere e luci di
  stato del vanilla; tolta la toppa a terra (`integration_patch`). Da valutare: luce di
  stato e bagliore del focolare (`working_visualisations`).
- **Verifica** (scenario `tests/scenario/drill-check`, una trivella per direzione su un
  giacimento di ferro con una cassa sull'uscita, piu una a combustibile specchiata):
  minerale nella cassa in tutti i casi (elettriche 7, a combustibile 3 in 15 s), animazione
  diversa in 19 intervalli su 19 della sequenza, fumo sul camino.

### Centrale a vapore, versione 1 (2026-12-05)
Comandi: `tools/build_entity.sh offshore-pump`, `boiler`, `steam-engine`; modelli in
`tools/blender/entities/offshore_pump.py`, `boiler.py`, `steam_engine.py`; collegamento in
`data-final-fixes.lua`.
- **Pompa d'acqua** (1×2, 4 direzioni × 32 frame): corpo arancio sulla riva con ventola di
  raffreddamento che gira, braccio d'acciaio verso l'acqua con presa a griglia e anello a
  strisce, flangia d'uscita. Tolti gambe, parte sott'acqua, vetro e fluido del vanilla.
- **Caldaia** (3×2, 4 direzioni, statica): corpo cilindrico arancio con fasce scure e
  duomo, focolare di blocchi refrattari, tubi dell'acqua ai lati, tubo del vapore, camino.
  Il fuoco nella bocca è un layer glow (`pictures.<dir>.fire`), acceso dal gioco mentre
  brucia; verso sud la bocca è nascosta. Fumo dal camino (`smoke.<dir>_position`).
- **Motore a vapore** (3×5, 2 orientamenti × 32 frame): "turbina" (proposta B scelta
  dall'utente fra carenato, turbina e compatto a volano, confrontata col vanilla alla stessa
  scala): carcassa cilindrica arancio con anelli scuri su tre selle, tubo del vapore con
  manometro, generatore scuro con alette e coperchio arancio con ventola gialla che gira.
  Prima versione (cilindro, biella e volano su una piastra) scartata: "piuttosto brutto".
  **Profondità × √2 e body_height 0:** con la camera a 45° il basamento di 5 caselle ne
  occupava 3,5 e due motori in fila lasciavano un vuoto (visto in gioco); ora la catena
  verticale è continua.
- **Verifica** (scenario `tests/scenario/steam-check`: pompe nelle 4 direzioni su un lago e
  due centrali complete, motori verticali e orizzontali, con un carico): acqua in tutti i
  tubi, caldaie al lavoro, **4 motori a 900 kW**; animazione dei motori diversa in 19
  intervalli su 19 in entrambi gli orientamenti; fumo dal camino. Lo scenario sceglieva la
  casella sbagliata per la pompa a sud (sulla terra): corretto. Fuoco della caldaia di
  notte guardato il 2026-12-05: la bocca si vedeva appena (di fianco o nascosta verso
  sud); aggiunte tre feritoie incandescenti sul tetto del focolare (glow, visibili da
  ogni direzione) e una luce calda sul terreno attorno al focolare
  (`pictures.<dir>.fire_glow`, draw_as_light) mentre brucia. Verificato con gli
  screenshot notturni di steam-check (`notte-A.png`, `notte-B.png`).
- **Tronchetti della caldaia allineati ai tubi (2026-12-04):** l'utente vedeva il
  collegamento del vapore "in mezzo al nulla". La caldaia usa la prospettiva delle
  macchine (profondità × 0,71, metà altezza sul centro), i tubi quella delle caselle: il
  tronchetto del vapore finiva a metà caldaia e il collegamento era quasi una casella più
  su. Ora i tronchetti (acqua ai lati, vapore) sono disegnati per direzione fino al bordo
  delle caselle, alla quota e con il raggio dei nostri tubi (y modello = 0,5 − y gioco × √2).
  Verificato in `pipe-check` con 4 caldaie (N, E, S, O) e un tubo su ogni collegamento.
  Il tubo del vapore in quota andava in diagonale dal duomo e sembrava una barra storta
  (utente: "barra inclinata"): ora duomo al centro, tratti dritti con gomiti scuri e
  discesa verticale sul collegamento (dritto a nord e a sud, a L a est e a ovest).
  Prese dell'acqua "decentrate" (utente, 2026-12-05): il gioco le mette nella fila del
  focolare, non al centro (come il vanilla). Aggiunto un collettore che le unisce
  passando davanti al corpo, così si legge che l'acqua attraversa la caldaia.
  Casotti delle prese poco visibili e tubetti "per aria" a zoom lontano (utente,
  2026-12-05): basamento scuro esteso all'impronta intera come la vede il gioco (i
  tronchetti corrono sopra il basamento, non sull'erba), casotti arancio più grandi a
  terra con coperchio scuro e fascia a strisce, sella sotto ogni tronchetto.
- **Nota:** Steam a volte chiede conferma per avviare il gioco con `--load-scenario`; senza
  conferma il gioco non parte (il lancio resta in coda). **Risolto il 2026-12-05:** con il
  file `steam_appid.txt` (contenuto `427520`) in `factorio.app/Contents/MacOS/` il gioco
  non si rilancia più attraverso Steam e parte subito con gli argomenti; va lanciato da
  quella cartella (`cd .../Contents/MacOS && ./factorio --load-scenario <nome>`), con Steam
  aperto. Se Steam verifica o aggiorna i file del gioco il file può sparire: ricrearlo.

### Tubi (2026-12-04)
Comandi: `tools/build_entity.sh pipe`, `pipe-to-ground`, `pipe-covers`; pezzi comuni in
`tools/blender/pipe_common.py`; collegamento in `data-final-fixes.lua`.
- **Stile:** acciaio verniciato chiaro con flange scure imbullonate su ogni bordo collegato
  (due caselle vicine formano una flangia unica), giunti a T e a croce come tamburo scuro,
  curve piegate con saldatura, terminali e tubo isolato con tappo cieco a strisce.
  Profondità × √2 come nastri e motore: i pezzi combaciano sul bordo delle caselle.
- **Tubo:** tele fisse 128×128, una riga del foglio per ognuna delle 18 varianti di
  `pipe.pictures`. **Finestra:** cassetta scura con oblò; come nel vanilla l'oblò è un buco
  trasparente (holdout nel render) e il gioco ci disegna sotto il fondo nero (righe
  `*_window_background`) e il fluido (`*_window_bounding_box` calcolati dallo script). Con
  l'oblò opaco l'acqua non si vedeva (provato in gioco).
- **Tubo sotterraneo:** 4 direzioni, pozzetto scuro con coperchio d'acciaio e fascia a
  strisce sul lato interrato.
- **Coperture dei collegamenti liberi** (`fluid_box.pipe_covers`): tronchetto con flangia e
  tappo cieco a strisce, disegnato nella casella accanto alla macchina. Sostituite in tutti
  i fluid box che usano quelle del gioco base (31: caldaia, pompe, motori, serbatoi, ecc.);
  quelle di altri mod restano.
- **Verifica** (scenario `tests/scenario/pipe-check`: tutte le giunzioni, tubi sotterranei
  nelle 4 direzioni, serbatoi e caldaia senza tubi, acqua da una pompa): pezzi allineati,
  acqua visibile nelle finestre (26 tubi pieni), finestre nere nei tubi vuoti, coperture al
  posto giusto su serbatoio, caldaia e pompa. Vetrina: linea d'acqua dal laghetto con
  tubi sotterranei.
- **Asse dei tubi sul centro della casella (2026-12-04):** l'utente vedeva tubo e anteprima di
  piazzamento "sopra/staccati". L'asse del modello sta a quota 0,32 e la camera lo alzava
  di 0,23 caselle; ora gli sprite di tubo, tubo sotterraneo e coperture hanno
  `shift = (0, 0,2263)` (`SCREEN_LIFT` in `pipe_common.py`), come i tubi del gioco base. I
  tronchetti di caldaia, pompa e motore sono disegnati per direzione con
  `pipe_common.stub()`, che calcola il punto del modello che cade sull'asse dei tubi
  (tiene conto di body_height e profondità allungata). Verificato con `pipe-check` (4
  caldaie) e `steam-check` (pompe nelle 4 direzioni, 4 motori a 900 kW).
- **Ancora vanilla:** i resti del tubo distrutto. Le macchine col tubetto proprio
  `pipe_picture` sono solo assembler 2 e 3 (da fare con le varianti di livello).

### Serbatoio, versione 1 (2026-12-05)
Comando: `tools/build_entity.sh storage-tank`; script `tools/blender/entities/storage_tank.py`.
- **Forma (proposta A, scelta dall'utente fra cilindro, sfera su gambe e largo e basso):**
  cilindro verticale d'acciaio chiaro con tre fasce scure, tetto a cupola bassa, passo
  d'uomo e sfiato, scala gialla sul fronte destro, basamento scuro su tutta l'impronta 3×3
  con bordo a strisce.
- **Collegamenti:** due orientamenti come il vanilla (`two_direction_only`). In ogni angolo
  collegato un collettore scuro con volantino giallo, dove arrivano i tronchetti
  (`pipe_common.stub`, sull'asse dei tubi) e da cui parte un tubo verso il corpo. Sud e
  ovest riusano gli sprite di nord ed est.
- **Indicatore di livello** sul fronte: cornice scura con vetro trasparente (holdout); il
  gioco disegna sotto il fondo nero (`window_background`, senza shift: il gioco lo mette
  sul `window_bounding_box`, con lo shift del ritaglio finiva sotto il basamento) e il
  fluido, che sale dal basso col livello.
- **Verifica** (scenario `tests/scenario/tank-check`): tubi su tutti e quattro i
  collegamenti nei due orientamenti, giunti sui collettori; serbatoi vuoto, a metà
  d'acqua, pieno di petrolio e di vapore (12112, 25000, 15000 letti dal report): acqua a
  metà del vetro, vapore bianco, petrolio scuro, vuoto nero. Da lontano (zoom 1) corpo,
  basamento e volantini restano leggibili. Vetrina: serbatoio sulla linea d'acqua, si
  riempie dalla pompa; 10 serbatoi nell'inventario.

### Scelte per le strutture rimaste (dal 2026-12-07)
Per ogni struttura: tre proposte accanto al vanilla, l'utente sceglie, poi si implementano
tutte in sequenza. Script in `tools/blender/proposals/`; le schede contengono sprite
vanilla e restano fuori dal repository. Le proposte sono render fermi, solo verso nord:
orientamenti, animazioni, luci e verifica in gioco arrivano con l'implementazione.

Lotto 1, scelte del 2026-12-07:

| Struttura | Scelta |
|---|---|
| Pannello solare | B rifatta, quattro file inclinate a 45° verso ovest |
| Accumulatore | C, due condensatori con bobina |
| Turbina a vapore | C, doppio stadio |
| Scambiatore di calore | B, due colonne |
| Tubo di calore | B rifatta, due alette per casella |
| Reattore nucleare | A, cupola |
| Pompa | C, in linea con freccia |
| Pompa petrolio | C, testa pozzo con separatore |
| Raffineria | B, due colonne e scambiatori |
| Impianto chimico | A, due reattori |

Lotto 2, scelte del 2026-12-07 (ultima colonna), script `lotto2_medie.py` e `lotto2_grandi.py`:

| N. | Struttura | A | B | C | Scelta |
|---|---|---|---|---|---|
| 11 | Forno in acciaio | altoforno | camera corazzata | forno a tamburo | **C** |
| 12 | Forno elettrico | arco elettrico | due crogioli a induzione | muffola con scambiatori | **A** |
| 13 | Centrifuga | tre cestelli | cascata di colonne | rotore unico | **A** |
| 14 | Laboratorio | cupola geodetica | camera bianca | camera di prova centrale | **A** |
| 15 | Radar | parabola | antenna ad arco | pannello a schiera | **A** |
| 16 | Trasmettitore (beacon) | guglia con isolatori | anelli orbitali | quattro piloni | **C** |
| 17 | Roboport | torre con iride | hangar basso | alveare a due piani | **A** |
| 18 | Lampada | faro basso | lanterna | proiettore | **C** |
| 19 | Silo | pozzo con bracci robotici | torre di servizio | bunker ottagonale a petali | **A** |
| 20 | Piattaforma di atterraggio | piazzola rialzata | due pozzi di raccolta | baia con carroponte | **A** |

Lotto 3, scelte del 2026-12-07 (ultima colonna), script `lotto3_circuiti.py` e `lotto3_famiglie.py`.
Le famiglie ridisegnano anche il primo livello (nastro, inseritore, assemblatore 1):

| N. | Struttura | A | B | C | Scelta |
|---|---|---|---|---|---|
| 21 | Combinatori (4) | centralina con leggio | scheda a vista | modulo blindato | **C** |
| 22 | Interruttore | sezionatore a lama | camera d'arco | contattore rotante | **C** |
| 23 | Altoparlante | trombe su palo | colonna sonora | sirena a quattro vie | **C** |
| 24 | Pannello display | leggio | totem | monitor su braccio | **C** |
| 25 | Nastri, sdoppiatori, sotterranei (3 livelli) | gomma e frecce | piastre d'acciaio | rulli cromati | **A** |
| 26 | Inseritori (5) | doppia piastra e pistoni | bracci tubolari | trave scatolata | **A** |
| 27 | Assemblatori (3) | isola robotizzata | macchina a ingranaggi | pressa a colonne | **A** |
| 28 | Casse logistiche (5) | portelli scorrevoli | telaio e iride | banda luminosa | **B** |

Colori dei livelli: nastri giallo/rosso/blu con 1/2/3 frecce o fasce; inseritori grafite (a combustibile),
giallo, blu, rosso (lungo), verde (a carico multiplo); assemblatori arancio/blu/verde.

Lotto 4, scelte del 2026-12-07 (ultima colonna), script `lotto4_treni.py`. Su richiesta dell'utente:
treni moderni e binari **monorotaia** (trave centrale bassa, convogli a cavallo della trave). Restano la
griglia e le giunzioni del gioco: cambia solo la grafica, quindi scambi e curve vanno verificati in gioco.

| N. | Struttura | A | B | C | Scelta |
|---|---|---|---|---|---|
| 29 | Binario monorotaia | trave d'acciaio | trave in cemento | guida magnetica | **A** |
| 30 | Segnali (semplice e a catena) | semaforo a colonna | barre luminose | faro ad anelli | **C** |
| 31 | Fermata | portale a mensola | totem con tabellone | banchina con pensilina | **A** |
| 32 | Locomotiva | muso aerodinamico | motrice con motori a vista | capsula a turbina | **C** |
| 33 | Vagone merci | carenato con tetto scorrevole | tre container | portelli a conchiglia | **A** |
| 34 | Vagone cisterna | cisterna unica carenata | tre serbatoi a cupola | due cilindri gemelli | **B** |

### Realizzazione delle scelte, lotti 1-4 (2026-12-07)
Tutte le strutture scelte sono implementate: 10 del lotto 1, 10 del lotto 2, le famiglie del lotto 3
(con il primo livello di nastri, inserter e assembler ridisegnato) e monorotaia, segnali, fermata e treni
del lotto 4.

**Catena.** `tools/build_entity.sh <nome>` riconosce i nomi in metallo (`tools/sheets/metal_names.py`) e
lancia `tools/blender/metal.py`; motore in `metal_run.py`, schede in `metal_lotto1.py` … `metal_lotto4.py`,
che riusano i modelli di `tools/blender/proposals/`. Il Lua è in `prototypes/metal.lua`: se gli sprite di
un'entità mancano resta quella vanilla, con la riga "sprite mancanti" nel log. Un solo Blender alla volta
(due insieme esauriscono la memoria Metal).

**Animazioni.** Immagine ferma per ogni verso, più una "toppa" animata che contiene solo i pixel che
cambiano (ventole, aste, ingranaggi, bracci) e uno strato di luci a parte.

**Monorotaia.** I capi di ogni pezzo sono misurati in gioco (`tests/scenario/rail-ends`). Ogni pezzo si
rende prolungato oltre i capi e si taglia sulla stessa retta del vicino. Negli scambi i rami si
sovrappongono: la trave è divisa nei cinque strati del gioco (traverse, anima, ala, fili arancio, guida)
e ala e guida hanno tinta piatta, così i rami si fondono qualunque sia l'ordine di disegno (difetto
segnalato dall'utente nello scambio a tre vie).

**Treni.** Locomotiva a 256 versi, vagoni a 128 (retro uguale al fronte), `apply_projection = false`
perché il modello ruota già sulla griglia. Carrelli separati, orientati dal gioco. Le parti arancio sono
grigie nello sprite e prendono il colore scelto dal giocatore (predefinito: il nostro arancio); la cisterna
non ha maschera, come nel vanilla. Il tetto del vagone merci si apre alla fermata.

**Verifica in gioco (2026-12-07).** `--dump-data` senza errori e nessuno "sprite mancanti". Due scenari:
- `metal-check`: tutte le entità nei loro versi, di giorno e di notte, tre scatti a pochi tick per il
  movimento (`tools/sheets/motion_check.py` misura i pixel cambiati) e il lancio del razzo. Si muovono in
  lavorazione assembler, forni, centrifuga, beacon, laboratorio, radar, impianto chimico, raffineria,
  pompe, turbine, nastri e splitter. Centrifuga, beacon e forno elettrico cambiano poco (luci, una ventola).
- `states-check`: accumulatori in carica e in scarica, iride del roboport, coperchi delle casse logistiche
  (visti aprirsi su passiva e richiesta; le altre tre hanno lo stesso codice ma nella prova nessun robot le
  ha usate), segnali verde, giallo, rosso e blu confrontati con lo stato letto dal gioco, treno in marcia
  con fari e luce di coda di notte. Il treno automatico prende il colore della fermata, come nel vanilla.

**Vetrina completa (2026-12-07).** `tests/scenario/showcase` rifatto (sostituisce quello del 2026-12-01):
`vetrina.lua` costruisce undici zone sempre al lavoro, con casse e tubi infiniti, reti separate per nucleare,
vapore e solare, robot logistici e un cantiere che si costruisce e si smonta, un orologio a circuiti che
accende una fila di lampade, il razzo che parte da solo e tre treni su un anello con la stazione a tre vie.
Pannello a sinistra per saltare da una zona all'altra. `showcase-check` usa la stessa mappa a velocità 8 e
scrive stati e scatti: in 25.200 tick (7 minuti di gioco) nessun errore, nessuna macchina senza corrente o
materiali, 8 lanci, 10 giri per treno e tutti e tre i rami usati.

**Fuori dal progetto (deciso dall'utente il 2026-12-07).** Niente grafica per ciò che serve al personaggio (si gioca in
god mode: automobile, carro armato, spidertron) né per il combattimento (torrette, mura, mine, robot da combattimento,
vagone d'artiglieria).

**Ancora del gioco base (controllato sul dump il 2026-12-07).** Le altre strutture costruibili in partita sono tutte nostre.
Restano (connettori dei circuiti fatti il 2026-12-08) i
resti delle strutture distrutte, binari vecchi (`legacy-*`) e oggetti solo da editor. Memoria: i fogli dei treni
pesano 92 MB su 134 MB di `graphics/`, da misurare nella Fase 5.

### Lotto 5: entità dei primi lotti rifatte in metallo (2026-12-07)
Chiesto dall'utente: sottostazione, cassa di ferro e trivella erano rimaste allo stile
precedente alla regola su materiali e densità. Rifatte tutte quelle nella stessa condizione,
mantenendo le forme già scelte: quattro pali (sottostazione compresa), casse di legno, ferro,
acciaio e infinita, magazzino, trivella elettrica e a combustibile (anche specchiata), fornace di
pietra, caldaia, motore a vapore, pompa d'acqua, serbatoio, tubi, tubi sotterranei e coperture.
- Modelli in `tools/blender/metal_lotto5.py`; tubi nei loro script con `pipe_common.metal()`.
  I vecchi script omonimi in `tools/blender/entities/` non sono più usati dalla build.
- Casse ancora distinte per tono: alluminio chiaro, ferro medio, blindata scura, azzurra.
- Trivelle, motore e pompa: corpo fermo più toppa animata (`moving` in `data-final-fixes.lua`);
  spie e brace delle trivelle accese solo al lavoro. Tolto il riflesso vanilla della pompa,
  che lasciava macchie nere nell'acqua.
- **Verificato in gioco** (`tests/scenario/rebuilt-check`, giorno e notte): tutti i versi in
  funzione, tubi allineati alle prese, uscita delle trivelle, fili di rame, rosso e verde sugli
  isolatori, fumo sui camini, livello nel serbatoio, movimento misurato fra scatti. Vetrina
  intera: 25.200 tick senza errori. Non misurate le prestazioni a schermo.
- Ancora vanilla, solo da editor: tubo infinito e interfaccia elettrica.

### Piazzola di atterraggio: portello sul pozzo (2026-12-07)
- Segnalato dall'utente: capsula fuori centro e sparizione irreale sulla superficie chiusa. Causa: i 30 punti
  di arrivo erano sparsi attorno alla H e la capsula veniva tagliata sul ponte.
- Ora il disco con la H è un portello a due ante (`landing_pad` in `tools/blender/metal_lotto2.py`): ante e pozzo
  sotto la capsula (`hatch`), labbro anteriore del ponte sopra (`lip`). Tutti gli arrivi cadono nel centro
  calcolato dal modello (`hatch_centre`); più capsule insieme si sovrappongono.
- Il gioco chiude il portello mentre la capsula scende: le ante si muovono solo nel 42% dell'animazione, a capsula
  già sparita. `hatch_opening_ticks` passa da 80 a 140: la consegna finisce circa un secondo dopo il gioco base.
- Verificato in gioco con `tests/scenario/pad-check` (uno scatto ogni 4 tick, giorno e notte): x della capsula
  sempre 0,750 come la H, ante chiuse dopo la sparizione, carico ricevuto a ogni lancio. Non provati più arrivi insieme.
- Razzo e capsula: scelta la proposta B, sezione seguente.

### Lotto 6: razzo e capsula (2026-12-07)
Proposta **B** "nucleo e quattro booster" fra le tre di `tools/blender/proposals/razzi.py` (A monostadio, C traliccio).
Sprite da `tools/blender/metal_lotto6.py` (`rocket-silo-rocket`, `cargo-pod`), collegati in `prototypes/metal.lua`.

- **Razzo**: modello ingrandito 1,12 per gli ingombri del gioco base; la capsula e disegnata dentro, nel punto di
  `cargo_attachment_offset` (0, -1,98). Strati: corpo, riflesso del getto e luci di posizione (`draw_as_glow`), cinque
  fiamme in 8 frame calcolate dallo script e mascherate dalla sagoma del razzo, ombra orizzontale come il gioco base.
  Fumo e bagliore attorno agli ugelli restano quelli del gioco.
- **Capsula**: stessi indici e numeri di frame di `procession_graphic_catalogue` (34 apertura, 13 atterraggio, 10 getto).
  I pannelli si ripiegano in due sul fusto; senza piazzola escono quattro zampe. Nuovi anche la capsula posata
  (`cargo-pod-container`), la caduta quando si smonta, il relitto e l'icona.
- **Verificato** con `rocket-check` (salita, accensione e partenza, giorno e notte; capsula a terra, caduta, relitto) e
  `pad-check` (due arrivi, x sempre 0,750, carico consegnato, ante che si chiudono a capsula sparita).
- **Limiti**: di notte la lampada nord della piazzola traspare debole dietro la capsula. Non provati: discesa vera
  senza piazzola (la capsula a terra e creata dallo scenario), arrivi contemporanei e Space Age.

### Lotto 7: robot logistico e di costruzione (2026-12-07)
Proposta **B** "turbina singola" fra le tre di `tools/blender/proposals/robot.py` (A quadricottero, C bimotore; tavole con
`robot_tavola.py`). Sprite da `tools/blender/metal_lotto7.py`, collegati in `prototypes/metal.lua` (`robot`).

- **Forme**: logistico = disco con quattro griffe, aperte da vuoto e chiuse col carico (spia verde o bianca); costruzione =
  cilindro con fascia gialla, saldatore e pinza. 16 versi, ombre a terra, luci visibili di notte, icone.
- **Girante**: il gioco anima solo `working`; `idle` e `in_motion` restano sul primo frame (misurato confrontando gli
  scatti col foglio). Per questo in volo le pale sono un solo frame sfocato dal movimento.
- **Abbattuti**: cadono girando con i nostri sprite, poi tre relitti per tipo. Esplosione e schegge restano del gioco.
- **Verificato** con `robot-check`, giorno e notte: consegne, 20 muri costruiti, riparazioni (la punta del saldatore cade
  sulle scintille del gioco), 6 abbattuti e 6 relitti, nessun errore.
- **Non provati**: riflesso sull'acqua (del gioco), reti con migliaia di robot, Space Age.

### Terreno naturale (2026-12-07)
Tre proposte provate in gioco sulla stessa mappa (`proposals/terreno.py`): A sobrio, B rigoglioso, C minerale. Scelta: **A**.

- **Texture** (`tools/blender/terrain.py`, circa 2,5 minuti per tutte): i 19 terreni naturali e la discarica hanno ciascuno un
  riquadro continuo di 16x16 tile (1024 px) con fili d'erba, sassi, crepe e increspature modellati, stessa camera e stesso sole
  delle strutture. Il colore medio di ogni terreno è nella tabella `TERRENI`. In tutto 35 MB.
- **Prototipi** (`prototypes/terrain.lua`): `material_background` con `count = 1` e `material_texture_width/height_in_tiles = 16`.
  Le maschere dei bordi sono quelle del gioco, per riferimento. Cambiano anche il colore sulla mappa e quello dell'acqua
  (`effect_color`). Cespugli secchi, chiazze di sabbia e fango e rocce restano sprite del gioco, intonati con `tint`, che può
  solo scurire un canale: togliere più arancione alle rocce le rende troppo scure.
- **Verificato** con `terrain-check` (mappa a seme fisso 4242): dump senza errori, tutti i 19 terreni sostituiti, differenza
  al bordo del riquadro pari a quella interna (0,94-1,14), riva, discarica nel lago, pavimentazioni accanto al suolo, i cinque
  minerali solidi leggibili su sei terreni.
- **Non verificato:** vista notturna, petrolio greggio sui nuovi suoli, memoria e frame time (Fase 5), Space Age.
- **Ancora del gioco:** alberi, cespugli, rocce, minerali, bordo marrone della riva.

### Pavimentazioni (2026-12-07)
Tre proposte provate in gioco sullo stesso piazzale (`proposals/pavimenti.py`): A cemento industriale, B piastre metalliche,
C fondazioni modulari. Scelta: **B**.

- **Superfici** (`tools/blender/paving.py`): pietra a cubetti con listelli d'acciaio, cemento in lastre 2x2 con cornice
  imbullonata, raffinato in lamiera mandorlata. Riquadri continui di 16x16 tile. Le strisce sono verniciate sullo stesso rilievo
  (verso come nel vanilla, viti scoperte). In tutto 15 MB.
- **Bordi:** cordolo, maschera e muro verso l'acqua (palancole d'acciaio; blocchi per la pietra), una variante per forma. Stanno
  sulla casella accanto al pavimento, che sconfina di 11 px.
- **Prototipi** (`prototypes/paving.lua`): `overlay_layout`, `mask_layout` e `background_layout` al posto di `spritesheet` e
  `layout`. Togliendo `layout` la mappa degli effetti dell'acqua perde le posizioni (schiuma a quadrati): vanno riscritte
  in `effect_map_layout` parte per parte. I cementi colorati usano le stesse immagini con il loro `tint`.
- **Icone** nuove per cemento, raffinato e le due versioni a strisce.
- **Verificato** con `paving-check`: dump senza errori; lati, angoli, rientranze, buchi, caselle isolate, contatto fra i tre
  materiali, riva con scalini e pozze, bordo della mappa, undici colori, notte; giunta del riquadro pari a un giunto interno
  (0,93-1,02).
- **Vetrina:** nuova zona "Pavimenti e terreni" (terreni affiancati, pavimenti, colori, lago con i moli); controllata con
  `showcase-check` fino a 1.800 tick, nessun errore.
- **Mattone e discarica (2026-12-08):** icone nuove da `tools/blender/item_icons.py` (tre blocchi di pietra impilati; cassone
  d'acciaio colmo di terra e sassi). Viste in gioco con quelle dei cementi: a terra, sui nastri, in una cassa, nell'inventario e
  nel menu di crafting, su 1x. Le due strisce (cemento e raffinato) nel menu si distinguono poco:
  viste tre alternative, scelto di lasciare quelle attuali.
- **Non verificato:** Space Age.
- **Ancora del gioco:** immagine della tecnologia della discarica.

### Rocce (2026-12-08)
Tre proposte per alberi, rocce e minerali (`proposals/natura.py`, schede con `natura_tavola.py`): A sobrio, B rigoglioso,
C minerale. Per le rocce scelta la **A** (blocchi spaccati, grigi e color sabbia). Alberi e minerali proposti giudicati
troppo simili al vanilla: vedi le due sezioni seguenti.

- **Modelli** (`tools/blender/rocks.py`): 128 varianti, quante ne ha il gioco per ciascuno degli otto tipi, dal masso
  enorme al sassolino; stessa gamma di misure del vanilla, collisioni invariate. In tutto 5 MB.
- **Prototipi** (`prototypes/terrain.lua`): `pictures` di entità e decorativi accetta un foglio solo o un elenco di sprite
  (non `sheets`): si usa l'elenco. Ombra a parte per i tre tipi grandi, dentro lo sprite per i sassi, come nel gioco.
- **Icone** e colore sulla mappa nuovi per i tre tipi grandi.
- **Verificato** con `rocks-check`: dump e caricamento senza errori; le 52 varianti grandi una per una, riquadri di collisione (big-rock),
  sassi, accanto alle strutture, notte, mappa naturale a confronto con lo stesso seme senza mod.
- **Non verificato:** icone nel menu, schegge quando si rompe una roccia (restano quelle del gioco), Space Age.

### Giacimenti (2026-12-08)
Secondo giro di proposte (D, E, F): scelta la **F**, lastre di minerale quasi a filo del suolo.

- **Come sceglie il gioco:** nel foglio di `stages` le colonne sono le varianti e le righe gli stadi; la variante di ogni
  casella è casuale (provato con un foglio numerato), quindi un disegno continuo su più caselle non si può fare.
- **Modelli** (`tools/blender/ores.py`): 16 varianti per 8 stadi. Tutte riempiono la stessa sagoma irregolare, che si
  incastra con se stessa; dentro le lastre cambiano e alcune, sciolte, coprono le giunzioni. Impoverendosi il giacimento
  perde lastre. Serve `randomize_visual_position = false`. Ferro, rame, carbone, pietra, uranio (con bagliore) e greggio.
- **Greggio:** pozza nera fra pietre, 4 varianti; bolle e fumo restano quelli del gioco.
- **Verificato** con `ores-check`, con e senza mod: dump e caricamento senza errori; tutti gli stadi su quattro terreni,
  con trivella, nastro e palo sopra, di notte, greggio con e senza pompa, giacimenti naturali (stesso seme). L'erba che
  cresce sui giacimenti c'è anche nel vanilla.
- **Non verificato:** uranio in un giacimento naturale (non c'è nella mappa di prova), Space Age.

### Alberi (2026-12-08)
Proposte A-F non scelte; al terzo giro (G tropicale, H deserto, I metallo) scelte **G e H insieme**: piante tropicali dove
è umido, del deserto dove è secco.

- **Modelli** (`tools/blender/trees.py`): 12 specie vive e 5 morte, 8 varianti l'una, con ceppi e icone. 48 MB (la cartella
  degli alberi del gioco: 40). Rigenerarle tutte richiede circa 24 minuti.
- **Assegnazione** (`prototypes/trees.lua`): ogni tipo del gioco ha già la sua fascia di umidità e temperatura, quindi basta
  cambiare la grafica; la generazione della mappa non si tocca. Bagnato: bambù, banano, palma da cocco. Umido: palma a
  ventaglio, areca, dattero. Medio: agave, yucca, fico d'India. Secco: ocotillo, euforbia, saguaro.
- **Inquinamento:** quattro stadi come nel gioco. Le palme perdono le foglie; i cactus si seccano grazie al tronco a 4 frame.
  Il grigio dell'ultimo stadio agisce solo sulle foglie, quindi i cactus non ingrigiscono.
- **Restano del gioco:** riflessi nell'acqua, suoni, particelle delle foglie (tolte ai cactus).
- **Verificato** con `trees-check`: dump e caricamento senza errori; tutte le varianti, stadi, ceppi, accanto alle strutture,
  notte, vento, mappa naturale e mappa arida a confronto con lo stesso seme senza mod.
- **Ombre mancanti una volta:** in un giro tre palme spezzate erano senza ombra; il foglio è corretto e al giro dopo c'erano
  tutte. Causa non accertata.
- **Prestazioni** con rocce, giacimenti e alberi nuovi: vedi Fase 5.
- **Non verificato:** icone nei menu, `tree-06-brown` in una mappa naturale (non cresce in quelle di prova; visto solo nei
  campioni), Space Age.

### Connettori dei circuiti (2026-12-08)
Il gioco usa una scatoletta gialla universale, messa in punti pensati per i suoi modelli: sui nostri finiva a mezz'aria o
sopra valvole e vetri. Ora ogni struttura ha un suo punto di montaggio.

- **Modelli** (`tools/blender/connectors.py`, fogli con `tools/sheets/connectors.py`, 0,3 MB): centralina d'acciaio con coperchio
  arancio, isolatori con cappuccio rosso e verde, spia di stato e spia di lettura; versioni da piano, da parete e a cavallo
  dei tubi. Sui nastri un portale di lettura con fascio ciano (7 forme per 4 combinazioni di fili).
- **Prototipi** (`prototypes/circuits.lua`): tabella dei punti per struttura e verso. Il gioco condivide la stessa tabella fra
  strutture diverse (caldaia e scambiatore): va sostituita, non modificata. Le ombre stanno sotto le strutture, quindi sui piani
  delle macchine l'ombra di contatto è dipinta nello sprite. Le altre strutture con la scatoletta del gioco (torrette, mura,
  caricatori) ricevono la centralina da parete nello stesso punto.
- **Magazzino** collegabile ai circuiti (prima era escluso).
- **Piazzola:** tolti i raccordi per i moduli di carico di Space Age, che lasciavano pezzi del gioco sul bordo. Con Space Age
  restano.
- **Verificato** con `circuits-check` (58 righe, tutti i versi, 16 giunzioni dei tubi, nastri dritti, curvi e con immissioni, spia
  verde e rossa, lettura, notte; stesso scenario senza mod): dump e caricamento senza errori; il magazzino trasmette il
  contenuto. `pad-check` e `showcase-check` senza errori.
- **Vetrina:** nuova zona "Connettori dei circuiti", dove ora parte la vista; un segnale alternato scambia le spie ogni 4 secondi.
  Provandola, le centraline dei bracci finivano dietro una cassa messa a sud: spostate di lato e più in alto. `circuits-check`
  e `showcase-check` rilanciati dopo lo spostamento, senza errori.
- **Non verificato:** torrette, mura e caricatori con la centralina generica, Space Age.

### Icone (2026-12-01)
`tools/blender/icon.py` rende l'entità a 256 px con la stessa vista del gioco, inquadrata
sui vertici del modello e con le parti emissive accese (compresa la fiamma); `build_sheet.py`
la riduce a 64×64 in `graphics/icons/<nome>.png`; `data-final-fixes.lua` (sezione 5) la
assegna all'oggetto e all'entità (la ricetta usa quella del prodotto). Per l'inserter c'è
una posa 3D apposta (braccio alzato, pinza aperta).
- **Verifica in gioco** (screenshot con interfaccia `visual-check/gui-inventory.png`):
  icone nuove nell'inventario (E), nella ricetta dell'inserter nel menu di crafting e
  nella barra rapida; leggibili anche a 32 px.
- **Schede del menu** (prototipi `item-group`, 128×128): `tools/sheets/group_icons.py`
  riduce a 128 px il render dell'icona di un'entità; `data-final-fixes.lua` (sezione 6).
  Fatta **Produzione** (nostro assembler), verificata nel menu E (segnalata dall'utente:
  mostrava ancora l'assembler vanilla) e **Logistica** (nostro nastro). Ancora vanilla:
  Intermedi, Combattimento.
- **Da decidere:** la scheda "combattimento" resta visibile perché contiene oggetti
  ancora disponibili (granata, lanciarazzi, armature, ecc.).
- **API 2.1:** `LuaPlayer.set_quick_bar_slot(pagina, slot, oggetto)` (tre argomenti).

### Pacchetto per il portale (2026-12-14)
Licenza MIT (`LICENSE`), `info.json` in inglese con `homepage`, `changelog.txt`, `thumbnail.png` (144x144, dal silo
della vetrina). `tools/package.sh` crea `build/industrial-reskin_<versione>.zip` con i soli file del gioco presi da git:
niente strumenti, test, documenti e `.json` degli sprite. Testi per la pagina in `docs/portal.md`.
- **Verificato:** zip da 225 MB e 1.345 file; caricato da una cartella di mod che conteneva solo lo zip, con lo scenario
  della vetrina: nessun errore, nessuno sprite mancante, scatti uguali a quelli del mod collegato.
- **Non verificato:** caricamento sul portale (lo fa l'utente) ed eventuali limiti di dimensione; Space Age; aggiunta a un
  salvataggio esistente.

## Fase 4 — Scenario di test
- Scenario in `tests/scenario/` che piazza le entità in tutte le direzioni, le fa lavorare e
  chiama `game.take_screenshot` a tick diversi (per controllare le animazioni).
- Script che avvia il gioco con lo scenario, aspetta gli screenshot e chiude.
- **Fatto quando:** un comando produce una cartella di screenshot da controllare.

## Fase 5 — Misure
- Uso di memoria e frame time con il mod attivo rispetto al vanilla, sul MacBook Air M4 16 GB.
- Consumo durante una sessione di prova con `sudo powermetrics` (chiedere all'utente di
  lanciarlo, serve la password).

### Risultati (2026-12-08)
MacBook Air M4 16 GB, a batteria, 2940×1846, Factorio 2.1.25 solo `base`. Stessi salvataggi caricati senza mod (V) e con
il mod (M), a turni alternati. I salvataggi li crea `tests/scenario/bench` (vetrina più una superficie naturale con seme
fisso), lanciato senza il mod: manca quindi il magazzino, che esiste solo nel mod.

| Vista (zoom) | GPU per fotogramma V / M | Memoria del processo V / M |
|---|---|---|
| vicino (1) | 2,57 / 2,45 ms | 2474 / 2393 MB |
| fabbrica (0,5) | 2,77 / 2,71 ms | 2539 / 2445 MB |
| tutto (0,25) | 3,34 / 3,29 ms | 2551 / 2456 MB |
| natura (0,3) | 6,05 / 5,95 ms | 2474 / 2382 MB |

- Mediane di 3 giri da 1200 tick con `--benchmark-graphics` (primi 120 fotogrammi utili scartati); memoria con `footprint`.
  60 fotogrammi al secondo in tutti i casi (16,7 ms disponibili). Le differenze di GPU sono dell'ordine della
  variazione fra un giro e l'altro: nessun rallentamento, non un miglioramento dimostrato.
- Memoria video stimata dal gioco: 1616 MB V, 1548 MB M. Avvio fino a "Factorio initialised": 6,0 s V, 6,1 s M.
- Simulazione (`--benchmark`, 6000 tick, 6 giri): circa 0,165 ms per tick V, 0,167 M.
- **Vista natura rimisurata con rocce, giacimenti e alberi nuovi** (3 giri alternati): GPU 6,10 ms V, 5,94 M; memoria 2485 MB
  V, 2415 M; memoria video stimata 1616 MB V, 1550 M. Il primo giro M ha dato 3,17 ms, fuori serie rispetto agli altri due
  (5,94 e 5,97): da non leggere come un guadagno. Le altre tre viste non sono state rimisurate.
- **Cosa pesa di più nella grafica:** i treni, 322 dei 436 milioni di pixel di `graphics/` (74%): locomotiva 182, vagone
  merci 84, vagone cisterna 57. Terreni e pavimenti 29. Il totale in memoria resta comunque sotto il vanilla.
- **Problema trovato e corretto: script dei fili** (`scripts/wires.lua`). A ogni palo posato si ripercorreva tutta la rete in
  un solo tick. Ora il ricalcolo avanza a passi, con un tetto di lavoro per tick, e più pali posati nella stessa rete si
  risolvono insieme. Misura con `tests/scenario/wire-bench` (pali medi, 10 pose per rete; nuovo: un palo ogni 5 tick, 3 giri):

  | Pali | Prima, per posa: mediana / massimo | Ora, per tick di lavoro: mediana / massimo |
  |---|---|---|
  | 100 | 1,5 / 2,5 ms | 0,7 / 3,3 ms |
  | 300 | 5,4 / 17 ms | 0,8 / 7,7 ms |
  | 1000 | 37 / 81 ms | 0,8 / 12 ms |
  | 3000 | 50 / 173 ms | 1,0 / 29 ms |

  I massimi nuovi sono picchi isolati che cadono in tick diversi a ogni giro, a parità di lavoro: rumore del sistema, non
  costo del calcolo (il 29 è uno solo su 1020 tick, gli altri sotto 10). Il prezzo: su 3000 pali un eventuale filo da rendere
  visibile compare dopo 2-3 secondi; il filo del palo appena posato resta immediato.
  Verificato: stessi fili visibili della versione vecchia su 30 reti casuali (130-415 pali); posa e rimozione casuali durante
  il ricalcolo, 0 violazioni su 1377 pali; salvataggio a metà ricalcolo, ripreso con lo stesso esito; `wire-rules`
  col mod, 0 violazioni. Non provato con robot veri in una partita.
- **Non misurato:** consumo (`powermetrics`), partite grandi con migliaia di robot, Space Age.

## Da fare: chiusura automatica dell'inventario (richiesta del 2026-12-01)
Quando il giocatore prende in mano un oggetto dall'inventario (E) per piazzarlo, la
finestra si chiude da sola. Regola proposta, da verificare in gioco caso per caso:
- solo se la finestra aperta è l'inventario del giocatore (non una cassa o una macchina);
- solo per oggetti piazzabili (edifici, nastri, inserter, pavimenti): split e riordino
  delle materie prime restano come oggi;
- split di uno stack piazzabile (clic destro): l'API non dice quale tasto è stato usato;
  idea da provare: se nello slot di partenza restano oggetti dello stesso tipo è uno
  split e la finestra resta aperta;
- impostazione del mod per attivarla o disattivarla.

## Fasi successive (non ora)
- Restyling della UI tramite `gui-style` e schermata dei tier personalizzata.
- Meccaniche alla Captain of Industry via script (colonia, lavoratori, manutenzione),
  eseguite a intervalli lenti e a lotti per non pesare sulle prestazioni.

## Domande aperte
- Le torrette di stato (verde/giallo/rosso) si possono legare allo stato reale della macchina
  con `status_colors`? Da verificare sulle entità che lo supportano.
