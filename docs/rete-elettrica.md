# Decisione 2026-12-01 — Rete elettrica: cabine senza fili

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

## Fatto quando
Un piccolo impianto è alimentato da micro cabine senza fili visibili, le spie mostrano
correttamente lo stato, e due zone sono collegate da una linea di tralicci con i collegamenti
cabina–traliccio disegnati.

## Evoluzioni possibili (non ora)
- Rete a lotti con cavi interrati e cabine che alimentano un lotto della griglia.
- Portata per cabina e per cavo, con rallentamento delle macchine in caso di sovraccarico.
- Anello di media tensione tra le cabine, che mantiene l'alimentazione se un tratto si interrompe.
