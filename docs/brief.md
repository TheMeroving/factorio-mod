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
