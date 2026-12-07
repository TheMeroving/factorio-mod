# Rete elettrica

## Decisione 2026-12-03 — pali sci-fi, fili e logica vanilla (prevale su tutto il resto)
Le cabine senza fili sono abbandonate. Motivo: l'utente vuole vedere, mentre trascina un
palo, se si collegherà; il gioco mostra l'anteprima del filo solo se i fili sono visibili,
e l'API non dà la posizione del cursore per costruire un'alternativa (vedi le prove sotto).
- Palo piccolo, palo medio, palo grande e sottostazione restano pali con i loro fili
  vanilla (anteprima durante il trascinamento compresa), stessa logica, ricette, ricerche.
- Cambia solo l'aspetto: pali moderni e sci-fi secondo `docs/style-guide.md`.
- Tolti: fili nascosti (`draw_copper_wires = false`), spia di stato, sensore nascosto
  `ir-pole-sensor`, cerchi di portata (restano nella cronologia di git, commit fd89de6).
- **Filo nostro** (2026-12-03, richiesta dell'utente: i fili verticali tesi creavano un
  effetto "griglia"): immagini globali `copper_wire` e `wire_shadow` sostituite (valgono per
  tutti i pali e per l'anteprima), generate da `tools/sheets/wire.py`. La curva della caduta
  è disegnata dentro l'immagine e il gioco la stira fra i pali; nessun parametro dell'API
  la regola, e per i fili nord–sud il motore la schiaccia: restano dritti comunque. Scelte:
  filo sottile (2 px della tela) grigio scuro `#4a4f57` all'85%, caduta più profonda (0,95
  dell'altezza della tela contro ~0,55 del vanilla), ombra al 35%. Verificato su una griglia
  4×4 di pali piccoli (`power-check`, `griglia.png`): fili orizzontali con curva morbida,
  verticali sottili e poco visibili, ombre tenui.
  **Correzioni dopo la prova dal vivo:** il grigio scuro era quasi invisibile → rame spento
  `#b9773a` pieno, spessore 2,5. I fili si univano in un punto sopra i pali: il gioco fa
  coincidere la **metà altezza** dell'immagine del filo con la linea fra i due agganci, e la
  prima versione aveva le estremità in cima; ora le estremità stanno a metà e, per una
  caduta più profonda, la tela è alta 128 px invece di 92 (dichiarato anche in
  `data-final-fixes.lua`, letta da `graphics/wire/wire.lua` scritto da `wire.py`).
  **Come il gioco disegna il filo** (misurato con un filo di prova a fasce colorate):
  fili non verticali = immagine intera stesa fra i due pali, con la riga di metà sulla
  linea degli agganci; fili verticali = linea sottile presa dalle **righe più basse**
  dell'immagine. Quindi il fondo della curva deve toccare l'ultima riga della tela: nella
  versione con la curva che si fermava 5 righe sopra il fondo i fili verticali sparivano
  (segnalato dall'utente). Ora il fondo della curva è sull'ultima riga e i verticali sono
  linee sottili color rame.
- **Pali davanti ai bracci degli inserter** (segnalato dall'utente): lo sprite del palo non
  ha un livello di disegno regolabile e i bracci stanno in un livello più alto. La parte del
  palo sopra 0,9 caselle è ridisegnata come `integration_patch` nel livello
  `higher-object-above` (sprite `<nome>-top.png`, prodotto da `build_sheet.py` tagliando lo
  sprite del colore); la base resta nell'ordine normale. Verificato nella vetrina
  (`showcase-zoom-*.png`): i fusti passano davanti ai bracci, i fili partono dagli isolatori.
  Rischio noto: un'entità alta subito a sud del palo verrebbe coperta dalla parte alta.

### Pali sci-fi, versione 1 (2026-12-03)
Script in `tools/blender/entities/` (`small_electric_pole.py`, `medium_electric_pole.py`,
`big_electric_pole.py`, `substation.py`), parti comuni in `tools/blender/electric_common.py`
(fusti rastremati, isolatori a dischi, proiezione dei punti dei fili); comando
`tools/build_entity.sh <nome>`; collegamento in `data-final-fixes.lua`, sezione 7.
- **Linguaggio comune:** fusti in composito grigio chiaro su basi scure, fasce arancioni,
  mensole d'acciaio, isolatori a dischi grigi; piede sul centro dell'entità come il vanilla,
  filo di rame a un'altezza simile al vanilla.
- **Palo piccolo:** fusto ottagonale sottile, testa d'acciaio con tre isolatori (rame al
  centro, circuiti ai lati). Prima prova con la testa più stretta: illeggibile a 64 px.
- **Palo medio:** fusto più robusto su base a gradino, anello a metà, mensola a T con puntoni.
- **Palo grande:** monopalo tubolare su fondazione 2×2, mensola larga con isolatori appesi
  (circuiti) e isolatore in cima (rame), due fasce arancioni.
- **Sottostazione:** blocco trasformatore con alette d'acciaio a est e a ovest, fascia
  arancione, coperchio scuro e tre isolatori passanti in cima.
- **Verifica** (`power-check`): `--dump-data` passa; collegamenti identici al vanilla; fili
  agganciati alle punte degli isolatori, ombre dei fili coerenti con la luce.

### Pali bassi e sottili (2026-12-03, prova dell'utente)
Fusti più bassi e circa un quarto più sottili, scelti dall'utente dopo due prove a confronto:
palo piccolo 1,7 caselle (era 3,2), medio 2,2 (era 3,9), grande 2,9 con la mensola a 2,6
(era 4,9 e 4,55); sottostazione invariata. Le teste stanno sotto i tetti delle macchine.
Effetto collaterale lasciato così per scelta dell'utente: con la caduta profonda del filo,
a metà campata il filo scende quasi a terra davanti alle macchine (si può ridurre con
`--height` di `tools/sheets/wire.py`).

### Collegamenti automatici e un solo filo visibile (2026-12-03)
**Regole vanilla misurate** (scenario `tests/scenario/wire-rules`, palo piccolo, portata 7,5):
il palo nuovo si collega al palo più vicino entro la portata; poi ad altri entro la portata
solo se stanno in una direzione ben diversa dai fili che ha già (triangolo: un filo solo;
quadrato: i due vicini a 90°, non la diagonale; gruppo fitto: i 4 più vicini a 90°); al
massimo 5 fili; un palo fra due reti separate le unisce; togliendo un palo, i vicini si
ricollegano solo se sono a portata fra loro, altrimenti la rete si divide. Il numero di fili
non cambia l'energia (una rete è l'insieme dei pali collegati, senza portate): conta solo
la ridondanza.
**Richiesta dell'utente:** vedere sempre un solo filo per palo posato, con i collegamenti
logici invariati. **Soluzione** (`scripts/wires.lua`): i fili con origine "script" non sono
mai disegnati dal gioco (`defines.wire_origin.script`). Il gioco collega il palo come nel
vanilla; subito dopo, dei fili nuovi resta visibile solo quello verso il palo più vicino e
gli altri vengono staccati e ricollegati con origine "script". Logica identica al vanilla.
- **Prima prova scartata:** `auto_connect_up_to_n_wires = 1` più collegamenti aggiunti da
  script. Il limite vale anche per il palo di arrivo: un palo in fila restava senza filo
  visibile, e nel gruppo fitto tre pali restavano staccati dagli altri (rete divisa).
- **Verifica** (`wire-rules`, report e screenshot `fila.png`, `quadrato.png`, `gruppo.png`):
  tutti i pali collegati in ogni caso; fila 2 fili visibili, quadrato 3 invece di 6, gruppo
  fitto una catena invece della ragnatela; i fili invisibili non compaiono.
- **Regola aggiunta (2026-12-03, segnalazione dell'utente):** ogni palo che ha almeno un
  collegamento ha almeno un filo visibile. La prima versione controllava solo il palo
  nuovo: un palo isolato che riceveva solo un filo invisibile restava collegato senza fili
  (nel report del caso "reti separate" era già visibile, non l'avevo notato), e dopo una
  demolizione i vicini potevano restare con soli fili invisibili. Ora la regola si
  controlla dopo ogni costruzione (palo nuovo e suoi vicini) e dopo ogni demolizione
  (vicini del palo tolto, al tick successivo, quando il gioco li ha già ricollegati): se
  manca un filo visibile, diventa visibile quello verso il palo collegato più vicino.
  Lo scenario `wire-rules` ora conta le violazioni della regola (0) e ha tre casi di
  demolizione in più (centro e bordo del gruppo fitto, centro di una catena fitta).
- **Regola 4 (2026-12-04, richiesta dell'utente):** seguendo i fili visibili, da ogni palo si
  arriva a una fonte di energia, se la rete ne ha una. Fonte = generatore, motore a
  vapore, pannello solare, accumulatore, interfaccia d'energia, ecc. nell'area di
  alimentazione di un palo. "Ricalcolo a passi" in `scripts/wires.lua`: calcola per ogni palo la
  distanza dalla fonte in numero di collegamenti, raggruppa i pali uniti da fili visibili
  e, finché un gruppo non contiene fonti, rende visibile il collegamento invisibile che
  porta più vicino alla fonte. Si ricalcola quando si costruisce o si toglie un palo e
  quando si costruisce o si toglie una fonte. Le reti senza fonte restano con la sola
  regola 3. Dal 2026-12-08 il ricalcolo avanza a passi su più tick (misure nel brief,
  Fase 5): su reti da migliaia di pali l'effetto può comparire dopo 2-3 secondi.
- **Verifica** (`wire-rules`, casi 11 e 12, screenshot `ramo-morto.png`, `fonte-aggiunta.png`):
  ramo morto (palo più vicino a un palo isolato che al palo sulla fonte): diventano
  visibili entrambi i fili; gruppo fitto con fonte aggiunta dopo: tutti i pali arrivano
  alla fonte. Report: 0 violazioni di "palo collegato senza fili visibili" e 0 di "palo che
  non arriva alla fonte".
- **Limite:** l'anteprima durante il trascinamento la disegna il gioco e mostra ancora tutti
  i fili possibili; dopo la posa ne resta visibile uno. I pali di una partita già esistente
  restano come sono (si convertono solo i pali posati da ora).

---

## Storico: decisione 2026-12-01 — cabine senza fili (abbandonata il 2026-12-03)

> **Documento autonomo, prevale sul brief.** Se `docs/brief.md` che hai prevede, per la
> fase 1b, la rete a lotti con cavi interrati o regole di collegamento modificate da script,
> questo documento la sostituisce: quella soluzione è rinviata a una fase futura.
> Aggiorna `docs/brief.md` di conseguenza.

Obiettivo: eliminare la ragnatela di fili di Factorio mantenendo la sfida dei pali, cioè
piazzarli senza ostacolare nastri e inserter. La logica elettrica resta quella vanilla;
cambiano aspetto e leggibilità.

## Principio: modifica solo cosmetica
Le quattro entità elettriche vanilla restano tali e quali nella logica: stesse aree di
copertura, stesse portate dei fili, stesse regole di collegamento (due pali si collegano se
la distanza è entro la portata del più corto dei due), stesse ricette, stesse ricerche,
stessa progressione. Cambiano solo grafica, visibilità dei fili e spia di stato.
Nessuno script modifica i collegamenti.

## Elementi

| Vanilla | Diventa | Fili | Spia |
| --- | --- | --- | --- |
| Palo di legno | Micro cabina piccola | Nascosti | Sì |
| Palo medio | Micro cabina media | Nascosti | Sì |
| Sottostazione | Cabina grande | Nascosti | Sì |
| Palo grande | Traliccio | Visibili, sobri | No |

## Cabine
- Grafica nuova, logica vanilla invariata.
- Fili di rame non disegnati (verificare in fase 0 la proprietà del prototipo che lo permette).
- Una cabina si collega a un traliccio esattamente come oggi un palo piccolo o medio si
  collega a un palo grande.
- La sfida di piazzamento resta identica a Factorio.

## Spia di stato
- Verde se la cabina riceve energia, rossa se no.
- Non occupa spazio: è disegnata sopra lo sprite della cabina con l'API di rendering, nel
  punto previsto dal modello (es. sul tetto), e segue la cabina.
- **Rilevamento, opzione preferita:** leggere le statistiche della rete elettrica a cui la
  cabina è collegata e verificare se c'è produzione. Da verificare in fase 0.
- **Rilevamento, riserva:** entità nascosta nella stessa casella della cabina, senza
  collisioni, non selezionabile, con consumo minimo: se riceve energia, la spia è verde.
- Aggiornamento a intervalli lenti (es. ogni 60 tick) e a lotti, per non pesare sulle
  prestazioni.

## Tralicci
- Restilizzazione del palo grande, con fili visibili; copertura e portata come il vanilla.
- Pensati per correre lungo i bordi e nei corridoi, fuori dalle aree costruite. Il gioco non
  vieta di farli passare sopra l'impianto, ma la grande portata dei fili permette di tenerli
  lontani dalle aree costruite.

## Aspetto dei fili
1. **Globale:** sprite del filo di rame e della sua ombra sostituiti con una versione più
   sottile, più scura e leggermente trasparente.
2. **Per tipo di palo:** micro cabine e cabina grande con fili nascosti; punti di aggancio
   del traliccio sugli isolatori in alto; punto di aggancio della cabina in basso, vicino a un
   passacavo, così il collegamento verso il traliccio sembra una linea che sale dalla cabina.
3. **Collegamento cabina–traliccio:**
   - se il motore lo disegna anche con i fili della cabina nascosti, si usa quello;
   - altrimenti lo script lo disegna con l'API di rendering: linee agganciate alle due entità,
     stile coerente con i fili dei tralicci, leggera curva ottenuta con alcuni segmenti.
     Da aggiornare quando si costruiscono o demoliscono cabine e tralicci.

Risultato atteso: nessun filo tra le cabine, fili sobri tra i tralicci, un filo dedicato tra
cabina e traliccio.

## Verifiche in fase 0
Fatte il 2026-12-02 con lo scenario `tests/scenario/power-check` (report in
`script-output/power-check/report.txt`, screenshot dei fili).
- [x] **Proprietà che nasconde i fili di rame:** `draw_copper_wires = false` nel prototipo del
      palo (impostata in `data-final-fixes.lua`, sezione 7, su palo piccolo, palo medio e
      sottostazione). Nessun filo disegnato tra due pali piccoli né tra palo medio e
      sottostazione; i collegamenti logici restano quelli vanilla (collegamento automatico,
      una sola rete).
- [x] **Filo tra cabina con fili nascosti e traliccio:** **non viene disegnato.** Basta che uno
      dei due capi abbia i fili nascosti (provato palo piccolo–palo grande e palo grande–palo
      medio). Il filo tra due tralicci resta visibile con la sua ombra. → Si usa la riserva:
      filo disegnato dallo script con l'API di rendering.
- [x] **Statistiche della rete per la spia:** **non bastano.** I generatori producono solo
      quanto viene consumato: una rete con sorgente ma senza consumatori dà 0 come una rete
      senza corrente, e una rete con energia molto scarsa (1 kW per 76 kW) dà produzione > 0
      mentre le macchine sono in `low_power`. → Si usa la riserva: sensore nascosto
      `ir-pole-sensor` (in `data.lua`, interfaccia elettrica da 1 kW con serbatoio da 1 kJ,
      senza collisioni, non selezionabile). Livello del serbatoio dopo 3 secondi: rete
      alimentata 1,00; senza sorgente 0,00; con sorgente e senza consumatori 1,00; energia
      molto scarsa 0,00. Con soglie (es. > 0,9 verde, < 0,1 rosso, in mezzo giallo) darebbe
      anche lo stato di energia insufficiente.
- [x] **Leggibilità della rete senza fili** (prova dal vivo dell'utente nella vetrina,
      2026-12-02): l'evidenziazione degli oggetti coperti quando si tiene in mano un palo
      funziona e basta per capire dove arriva la corrente. Manca un segnale sulla cabina
      appena piazzata che dica se è collegata alla rete: è la spia di stato, da fare.
      L'aspetto deve essere quello di una centralina, non di un palo (restyling da fare).

## Grafica, versione 1 (2026-12-02)
Script in `tools/blender/entities/` (`small_electric_pole.py`, `medium_electric_pole.py`,
`substation.py`, `big_electric_pole.py`), parti comuni in `tools/blender/electric_common.py`;
comando `tools/build_entity.sh <nome>`; collegamento in `data-final-fixes.lua`, sezione 7.
- **Micro cabina piccola / media:** armadio grigio su zoccolo scuro, tetto grigio medio, porta
  d'acciaio, targa gialla di alta tensione, alloggiamento della spia sul tetto, passacavo sul
  fianco est; la media è più alta e ha la griglia di ventilazione.
- **Cabina grande:** casetta 2×2 con porta, targa, griglia e alette del trasformatore a est.
- **Traliccio:** torre d'acciaio a crociere su 4 plinti, mensola con isolatori, fascia
  arancione in cima; fili agganciati all'isolatore in cima (rame) e alla mensola (circuiti).
- **Convenzione:** piede sul centro dell'entità come i pali vanilla; uno sprite solo
  (`direction_count = 1`) e un solo gruppo di `connection_points`.
- **Punti dal modello:** lo script Blender proietta in coordinate di gioco la spia, il
  passacavo e gli attacchi dei fili, sia sullo schermo sia la loro ombra sul terreno
  (`sprites.lua` → `points`): serviranno per disegnare la spia e il filo cabina–traliccio.
- **Prima prova scartata:** tetto in metallo scuro e targa piccola, la cabina sembrava una
  scatola nera.
- **Verifica:** `--dump-data` passa; nello scenario `power-check` le quattro entità compaiono,
  i collegamenti logici sono quelli vanilla, il filo tra tralicci parte dall'isolatore in
  cima e la sua ombra finisce sulla punta dell'ombra del traliccio.
- **Da fare:** filo cabina–traliccio disegnato da script, fili più sottili e scuri.

## Spia di stato, versione 1 (2026-12-02)
Codice in `scripts/cabins.lua`, richiamato da `control.lua`.
- **Sensore:** alla costruzione di una cabina (giocatore, robot, script, clonazione) si crea
  un `ir-pole-sensor` nella stessa posizione; alla rimozione (in qualunque modo:
  `register_on_object_destroyed`) si tolgono sensore e spia. All'avvio e quando il mod
  cambia (`on_init`, `on_configuration_changed`) sensori e spie vengono rifatti da zero.
- **Spia:** cerchio pieno disegnato con l'API di rendering sul punto `status_light` del
  modello, più un alone di luce dello stesso colore perché si veda di notte. Colori della
  guida di stile: verde `#2bff6a` serbatoio > 0,9; giallo `#ffb020` tra 0,1 e 0,9 (energia
  scarsa); rosso `#ff3b30` sotto 0,1. Il colore si cambia solo quando lo stato cambia.
- **Aggiornamento:** ogni 10 tick un lotto di cabine (un sesto del totale), quindi ogni
  cabina ogni 60 tick; le cabine appena costruite vengono lette dopo 15 tick.
- **Interfaccia di prova** (sola lettura): `remote.call("industrial-reskin", "cabin_states")`
  e `"sensor_count"`.
- **Verifica** (scenario `power-check`, `script-output/power-check/spie.txt`): verdi le
  cabine della rete alimentata e della rete con sorgente senza consumatori; rosse quella
  isolata e quella con energia scarsissima; tolta la sorgente principale, entro 2 s tutte le
  cabine di quella rete diventano rosse; demolita una cabina, il suo sensore sparisce.
  Screenshot ravvicinati: spie verdi e rosse leggibili di giorno, con alone di notte.
- **Non ancora visto in gioco:** lo stato giallo (energia scarsa ma non nulla).

## LED nell'anteprima durante il trascinamento (richiesta dell'utente, 2026-12-03)
Richiesta: tenendo in mano una cabina, il LED dell'anteprima dovrebbe dire, prima di
piazzarla, se si collegherebbe alla rete (come l'anteprima del filo del traliccio).
- **API 2.1 (doc-html/runtime-api.json):** non esiste la posizione del cursore mentre si
  muove il mouse (solo entità selezionata e contenuto della mano), quindi uno script non può
  disegnare nulla sull'anteprima.
- **Provato `active_picture` / `light` del palo** ("disegnato quando il palo è collegato a
  una rete elettrica"): acceso su tutte le cabine, anche isolate e senza sorgente. Per il
  gioco ogni palo appartiene a una rete; non distingue niente. Prova annullata.
- **Scelta dell'utente: cerchi di portata** (`scripts/reach.lua`). Mentre si tiene in mano
  un palo P (oggetto o fantasma), attorno a ogni palo Q entro 64 caselle dalla camera si
  disegna un cerchio di raggio min(portata P, portata Q) (`get_max_wire_distance`): è la
  regola del gioco, quindi un palo piazzato dentro un cerchio si collega a Q. Cerchi
  bianchi sottili, sul terreno, visibili solo a quel giocatore; ridisegnati quando cambia
  l'oggetto in mano, quando la camera si sposta di oltre 16 caselle o quando un palo viene
  costruito o tolto; tolti quando la mano non ha più un palo.
- **Verifica** (`power-check`, `script-output/power-check/cerchi.txt` e `cerchi.png`): con il
  palo piccolo in mano tutti i cerchi a 7,5; con il palo medio 7,5 attorno ai pali piccoli
  e 9 attorno a medi, grandi e sottostazione; mano vuota, nessun cerchio.

## Fatto quando
Un piccolo impianto è alimentato da micro cabine senza fili visibili, le spie mostrano
correttamente lo stato, e due zone sono collegate da una linea di tralicci con i collegamenti
cabina–traliccio disegnati.

## Evoluzioni possibili (non ora)
- Rete a lotti con cavi interrati e cabine che alimentano un lotto della griglia.
- Portata per cabina e per cavo, con rallentamento delle macchine in caso di sovraccarico.
- Anello di media tensione tra le cabine, che mantiene l'alimentazione se un tratto si interrompe.
