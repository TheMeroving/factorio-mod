# Guida di stile — grafica e suono

La grafica è il veicolo principale dell'immersione: con la camera fissa lo sguardo resta
sempre sull'impianto. Questa guida vale per ogni entità e ogni suono, nel mod e nel futuro
gioco. Versione 0.2 (2026-12-07: metallo dominante e densità del vanilla), da aggiornare quando una scelta viene confermata giocando.

Riferimenti visivi in `reference/`:
- `fabbrica_64px.png` — l'impianto alla risoluzione di gioco (il riferimento principale)
- `zoom_3x_64px.png` — come regge lo zoom
- `costruttore_64px_animato.gif`, `inserter_64px_animato.gif` — ritmo delle animazioni
- `palette.png` — i colori qui sotto

## 1. Identità
Industriale sci-fi, credibile e ordinato: un impianto vero, pulito, ben mantenuto, su un
altro pianeta. Ispirazione: Satisfactory per materiali e macchine, l'automazione industriale
reale per i dettagli (torrette di stato, pannelli operatore, strisce di pericolo).
Non è: post-apocalittico, sporco, steampunk, cartoon.

## 2. Palette
**Regola generale (utente, 2026-12-07): il materiale dominante è il metallo** — acciaio, ferro,
alluminio, con cromature possibili. Bianco e arancione colorano solo alcune parti e non devono
mai predominare: indicativamente metallo almeno il 70% della superficie visibile, arancione e
bianco insieme non oltre il 25%. Le entità fatte prima di questa regola (carrozzerie tutte
arancioni) vanno riviste.

| Ruolo | Colore | Uso |
| --- | --- | --- |
| Acciaio satinato | `#8a9097` | Corpi, recipienti, carcasse: il materiale principale |
| Alluminio | `#b4b8bc` | Coperture, carenature, alette, pannelli leggeri |
| Ferro brunito | `#5b5f64` | Telai, travi, selle, flange |
| Cromo | `#d0d4d8` lucido | Accenti: steli, aste, tubi lucidi, bordi |
| Vernice arancione | `#e8771e` | Accento identitario: motori, coperchi, una fascia o un pannello |
| Vernice bianca | `#d9d6cf` | Accento: quadri, calotte, pannelli secondari |
| Metallo scuro | `#3a3e44` | Basamenti, cornici, griglie |
| Gomma | `#1f2124` | Tappeti dei nastri, guarnizioni |
| Cemento | `#8e8b84` | Pavimenti e fondazioni |
| Pericolo | `#f2b705` + `#1c1c1c` | Solo bordi di zone di lavoro e basamenti |
| Incandescenza | `#ff6a10` | Solo parti emissive (fornaci, metallo fuso) |
| Schermi HMI | `#47c8ff` | Solo display e pannelli operatore |
| Stato: lavora / attesa / problema / spento | `#2bff6a` / `#ffb020` / `#ff3b30` / `#55585c` | Solo torrette e spie di stato |

Regole:
- I colori di stato si usano **solo** per comunicare uno stato, mai come decorazione.
- L'arancione identifica le macchine come accento (un elemento ben visibile per macchina), la
  logistica (nastri, tubi) non lo usa: così le macchine emergono anche se sono di metallo.
- Ogni famiglia di prodotti ha un colore distinguibile anche a 64 px.

## 3. Materiali
- **Vernice:** ruvidezza media, usura leggera (variazione di tono, non graffi visibili).
- **Acciaio e ferro:** metallici, satinati o bruniti, fughe delle lamiere e rivetti visibili,
  bordi consumati più chiari, cavità più scure.
- **Alluminio:** più chiaro e opaco dell'acciaio. **Cromo:** lucido, solo su parti piccole.
- **Gomma:** opaca, quasi nera.
- **Cemento:** opaco con leggera variazione, lastre separate da giunti.
- L'usura è sempre sottile: l'impianto è curato. Niente ruggine, niente sporco marcato.

## 4. Forme
- **Spigoli smussati** su tutto (bevel), nessuno spigolo vivo.
- **Densità del vanilla (utente, 2026-12-05):** il livello di dettaglio si confronta con gli
  sprite del gioco base, non con le nostre prime entità. Massa su tutta l'impronta, poche
  superfici piatte vuote, molti pezzi veri: tubazioni con curve e flange bullonate, rivetti,
  valvole, manometri, cavi, cassette, passerelle. A 64 px i singoli pezzi possono fondersi,
  ma la silhouette e gli accenti di colore devono restare leggibili (sezione 7).
- **Ogni macchina ha una silhouette unica** riconoscibile dal contorno: camino per le
  fornaci, ventole sul tetto per i costruttori, braccio per gli inserter.
- **Gerarchia dei volumi:** basamento scuro, corpo di metallo, accenti arancio e bianchi sugli
  elementi funzionali (motori, ventole, quadri, coperchi).
- **Proporzioni:** le macchine riempiono la loro impronta lasciando un margine di ~5%.

## 5. Luce e camera
- Camera ortografica fissa; angolazione da calibrare sugli sprite vanilla (mod) o da
  scegliere nel prototipo (gioco), poi identica per tutte le entità.
- Sole da sinistra in alto, leggermente caldo; cielo freddo come luce ambiente.
- Ombre nette ma non nere, sempre nella stessa direzione.
- Di notte le parti emissive restano accese (fornaci, schermi, torrette di stato):
  devono raccontare la fabbrica anche al buio.

## 6. Animazioni
- **Cicli brevi che sfruttano le simmetrie** (4 pale → 90° per ciclo).
- **Ritmi diversi per macchine diverse,** così l'impianto non pulsa all'unisono.
- **Accelerazioni e rallentamenti** nei movimenti dei bracci e delle presse, mai velocità
  costante a scatti.
- **Movimenti secondari:** piccole vibrazioni, spie che lampeggiano, fumo dai camini.
- **Da ferma** la macchina è immobile e la torretta cambia colore: lo stato si capisce
  anche senza movimento.

## 7. Test di leggibilità (obbligatori per ogni entità)
1. **Dimensione reale:** si riconosce a 64 px per tile?
2. **Silhouette:** si riconosce dal solo contorno nero?
3. **Bianco e nero:** si distingue dalle entità vicine senza colore?
4. **Display 1080p / occhiali AR:** si legge su uno schermo Full HD visto da lontano?
5. **Nel contesto:** accanto alle altre entità sembra dello stesso mondo?

## 8. Suono
Il suono completa l'immersione; nel mod si sostituiscono i `working_sound` e gli altri
suoni dei prototipi, e gli stessi file serviranno al gioco.

**Direzione:** meccanico, industriale, piacevole per sessioni lunghe. Niente frequenze acute
fastidiose, niente ripetizioni troppo evidenti.

**Strati:**
- **Ambiente:** vento leggero e tono del pianeta, sempre presente, molto basso.
- **Impianto:** un ronzio di fabbrica che cresce col numero di macchine in vista; invece di
  far suonare centinaia di loop identici, si aggregano.
- **Macchine:** loop di lavoro per tipo (ventole, pressa che batte, fornace che rumoreggia),
  che si fermano quando la macchina è ferma.
- **Eventi:** pezzi depositati, costruzione completata, droni in volo; brevi e discreti.
- **Avvisi:** un suono leggero quando una macchina passa in "problema", mai un allarme
  insistente (coerente con il gioco senza sconfitta).

**Regole:**
- Suoni spaziali: solo ciò che è vicino alla camera, con volume legato allo zoom.
- Variazione casuale leggera di intonazione e volume per evitare l'effetto "loop".
- Ogni macchina ha una firma sonora riconoscibile, come ha una silhouette.
- **Licenze:** solo suoni creati da noi o con licenza compatibile con un prodotto
  commerciale (es. CC0). Annotare la fonte di ogni file in `sounds/CREDITS.md`.

**Musica (più avanti):** ambient elettronica minimale, che cambia con le fasi dell'impianto.
