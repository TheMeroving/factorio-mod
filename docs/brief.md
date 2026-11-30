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

## Fase 1b — Rete elettrica a cabine e cavi interrati
Meccanica voluta fin dall'inizio: aggiunge varietà logistica in modo realistico.
- **Lotti:** griglia fissa della mappa, 16×16 caselle (dimensione in una costante, da tarare).
- **Cabina:** palo elettrico con area di alimentazione nulla e portata dei fili minima. Quando
  viene piazzata, lo script crea al centro del suo lotto un palo nascosto con area esattamente
  pari al lotto, collegato alla cabina; alla rimozione lo elimina. Un solo lotto per cabina:
  se il lotto ha già una cabina, il piazzamento viene annullato con un messaggio.
- **Cavo interrato:** minipalo da una casella, senza area di alimentazione, portata dei fili
  di una casella, fili non disegnati; si posa trascinando. Grafica: canalina a terra.
- **Collisioni:** nuovo livello di collisione (Factorio 2.0) che fa collidere il cavo con gli
  edifici ma non con nastri, binari e tubi. Modificare le maschere di collisione delle entità
  con attenzione, documentando ogni tipo toccato.
- **Sottostazione e traliccio:** restilizzazione di sottostazione e palo grande. Lo script
  scollega, al momento della costruzione, i collegamenti non ammessi: il traliccio si collega
  solo a sottostazioni e centrali grandi.
- **Pali vanilla:** palo piccolo e medio tolti da ricette e ricerche.
- **Fuori da questa fase:** limite di potenza per cabina e per cavo (richiede sotto-reti
  collegate da trasformatori; si valuta dopo aver giocato).
- **Misura:** costo in prestazioni di qualche migliaio di caselle di cavo.
- **Fatto quando:** si alimenta un piccolo impianto con centrale, cavi interrati e due cabine;
  i nastri passano sopra i cavi; gli edifici non si possono costruire sopra.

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

## Fase 4 — Scenario di test
- Scenario in `tests/scenario/` che piazza le entità in tutte le direzioni, le fa lavorare e
  chiama `game.take_screenshot` a tick diversi (per controllare le animazioni).
- Script che avvia il gioco con lo scenario, aspetta gli screenshot e chiude.
- **Fatto quando:** un comando produce una cartella di screenshot da controllare.

## Fase 5 — Misure
- Uso di memoria e frame time con il mod attivo rispetto al vanilla, sul MacBook Air M4 16 GB.
- Consumo durante una sessione di prova con `sudo powermetrics` (chiedere all'utente di
  lanciarlo, serve la password).

## Fasi successive (non ora)
- Restyling della UI tramite `gui-style` e schermata dei tier personalizzata.
- Altre entità: elettricità, logistica, terreno, alberi.
- Meccaniche alla Captain of Industry via script (colonia, lavoratori, manutenzione),
  eseguite a intervalli lenti e a lotti per non pesare sulle prestazioni.

## Domande aperte
- Le torrette di stato (verde/giallo/rosso) si possono legare allo stato reale della macchina
  con `status_colors`? Da verificare sulle entità che lo supportano.
