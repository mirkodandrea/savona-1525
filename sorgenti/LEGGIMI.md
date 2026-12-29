# Savona, 1525

> Questa è la copia dei sorgenti pubblicata nel repository: mancano la cache, i file generati e alcuni materiali di studio. Che cosa manca e come si ricompila la pagina è scritto nel [README principale](../README.md#sorgenti).

Ricostruzione 3D navigabile nel browser. Per aprirla, dalla cartella del progetto:

    python3 -m http.server 8525 -d web

poi http://localhost:8525. Funziona senza rete.

- `web/` pagina, codice (`src/`), texture e modello
- `generatore/` geometria procedurale in Python; `dati.py` contiene le coordinate ricalcate dalle piante storiche, con le fonti
- `genera.sh` rigenera tutto (variabili `PY` e `NM`, spiegate nello script); `costruisci.sh` prepara il visualizzatore e aggiorna i portali se necessario

- `deriva.sh` ricava dalla città già costruita tutto il resto: nomi delle vie (`toponimi.py`), griglia dei passi (`persone/griglia.mjs`), consegne (`consegne.py`), scale a pioli (`persone/scale.mjs`), corde e stanghe provate una per una (`persone/corde.mjs`), mappa a penna (`veduta.mjs`, `veduta.py`). Lo chiama `genera.sh`, salvo `SENZA_DERIVATI=1`; `PW` indica `index.mjs` di playwright-core. Dura circa sette minuti
  - ordine: nomi e usura, griglia senza covoni, scelta dei covoni, griglia definitiva, consegne, corde e mappa. `persone/covoni.mjs` cerca attorno a ogni torre i posti dove cade un covone, prova il tuffo col personaggio e controlla che la via resti aperta; scrive `persone/fieno.json`
- chiese minori (`chiese_minori.py`): S. Agostino, S. Andrea, S. Erasmo, S. Nicolò e i magazzini del molo; `aree()` dice a `citta.py` quali case togliere, senza rilottizzare gli isolati. `semi_arredo.json` tiene ferma la sequenza dell'arredo (`Contato` in `strade.py`): aggiungere o togliere case non rimescola le altre. Si riscrive solo con `REGISTRA_SEMI=1 python citta.py`, se si vuole cambiare l'ordine di tutto
- fronte mare a levante (`costa.py`): scogliera e strade fra la Torretta e S. Giacomo, spiaggetta della Quarda, calata, pontili, fasce di Valloria, cappella di S. Lucia
- roccia del Priamàr: `roccia.py` costruisce il volume, `scogli.py` posa le scansioni di Poly Haven (in `riferimenti/priamar/scansioni`; fonti e autori in `riferimenti/priamar.md`)
- tavoli da gioco del Brandale e della Maddalena: `gioco.py`; il foglio delle carte è `web/tex/carte_diff.webp`
- caracca del tour: cartella `nave/` (vedi `nave/README.md`) e `web/src/pelle_nave.js`
- specchio del marmo sul sagrato: `web/src/sagrato.js`
- vie e piazze: tracciato e nomi in `dati.py` e `citta.py`, fonti e certezza in `generatore/VIE_E_PIAZZE.md`. `piazze.py` allestisce banchi, panche, bilance, botti e reti secondo l'uso di ciascuna piazza
- selciato: `selciati.py` (che cosa va in quale via, `vie.bin` e `vie.png`) e `web/src/selciati.js`; fonti in `generatore/SELCIATI.md`. Le due texture si rifanno solo con `selciati.py texture`
- intonaci: `usura.py` dà a ogni casa un grado di rovina (`usura.png`, un valore per metro, 128 = medio): curate nelle vie dei nobili e dei drappieri, trascurate verso le mura e nei borghi. Il visore lo legge come secondo canale delle quote, perché il materiale dei muri usa già tutte le 16 immagini ammesse
- persone (solo nel gioco): corpi e vesti in `persone/tipi.py` e `corpi.py`, movimenti in `mosse_folla.py`; volti, parlato, denti ed espressioni si calcolano in `web/src/viso.js`; i limiti degli arti in `vincoli.js`
- `genera.sh` accetta `SENZA_LUCE=1`: salta il calcolo della luce interna della cattedrale (circa 2 minuti). Va rifatto se cambiano forme o aperture. Le direzioni del sole stanno in `generatore/soli.json`
- modello: terreno, monumenti, navi e case stanno in `generatore/cache/lod/*.glb`; nel sito vanno a celle di mappa (`web/data/celle/`), `arredo.glb` + `arredo.bin` (oggetti di strade e porto, posati come istanze), `luce.bin` (luce interna)
- caricamento a richiesta: `celle.mjs` divide il modello in celle con tre fasce (base sempre in memoria, media, fine; i vertici sono gli stessi del modello), `web/src/celle.js` le chiede per vicinanza e direzione e le lascia quando sono lontane, `operaio.js` le apre in lavoratori insieme agli alberi degli urti; `trame.js` fa lo stesso con le immagini (`tex/m` metà lato per partire, `tex/p` un ottavo per dipinti e rilievi lontani). Con `?foto=1` si carica tutto prima di partire: lo usano griglia, corde, veduta e filmato
- copie nel browser: `impronte.mjs` scrive nella pagina l'impronta di ogni file (l'indirizzo cambia solo se cambia il contenuto) e comprime in `data/z` i binari che ci guadagnano; `web/sw.js` tiene i file già scaricati e apre il sito anche senza rete. Su localhost è spento: per provarlo, `?sw=1`; per spegnerlo altrove, `?sw=0`. `web/data/celle`, `web/data/z`, `web/tex/p`, `web/operaio.js` e `web/sw.js` vanno pubblicati con il resto
- verde: `verde/semina.py` decide dove crescono orti, alberi, vigne, edera ed erbe (chiusi da muri, quasi mai nelle vie), `verde/piante.py` li costruisce, `web/src/verde.js` li disegna. L'atlante delle foglie si rifà solo a mano, con `verde/scarica.py` e `verde/atlante.py`. Olmi, querce, ulivi, fichi, meli e aranci vengono da tre modelli di Poly Haven (CC0, glTF 1k): `island_tree_01` e `island_tree_02`, scansioni di Rob Tuytel ripulite da Rico Cilliers, e `tree_small_02` di Rico Cilliers (il melo): `verde/scansioni.py` alleggerisce tronco e rami e fotografa i rametti veri; anche questo si rifà solo a mano e scrive `verde/scansioni.npz` e `web/tex/alberi.webp`
- scale a pioli del gioco: forma, maglie e movimento in `web/src/scale.js` (stato `scala` di `eroe.js`), posti in `web/data/scale.json`, trovati e provati dal personaggio con `generatore/persone/scale.mjs` (`scale_cerca.js`, `scale_prova.js`), che `deriva.sh` lancia prima della griglia definitiva. Legno: `tex/i_pertica_*`, da `ricerca/superfici/pertica` con `tex_scale.py`
- corde, pali e stanghe del gioco: fisica in `web/src/corde.js`, posti in `web/data/corde.json`. In cima alle torri lo sguardo sceglie fra fune e tuffo (`scelta()` in `eroe.js`)
- arredo delle strade e del porto: `generatore/strade.py`; facciata: `facciata.py` e `rosone.py`; interno: `interno.py`
- `riferimenti/` foto da Wikimedia Commons con autore e licenza in `crediti.json`; le versioni ritagliate delle foto CC BY-SA restano CC BY-SA

Fonti, elementi documentati e ipotesi: pulsante "Fonti" nella pagina.
Pacchetti usati: three 0.188.0, n8ao 2.1.2, postprocessing 6.39.6, three-mesh-bvh, esbuild 0.28.2, @gltf-transform/cli.

## Tour narrato

Otto capitoli, circa sei minuti, in italiano e in inglese.

- copione e regia: `scene/tour.scena`, con il testo nelle due lingue, le riprese, la luce e gli effetti accanto alla frase in cui accadono; guida in `scene/LEGGIMI.md`. `generatore/scena.mjs` lo controlla e ne ricava `web/data/regia.json` e i tempi di progetto `web/data/tour-prova.json`; lo lancia `costruisci.sh`
- `SAVONA_1525_COPIONE.md` e' il testo da rileggere: se non coincide piu' con la scena, la costruzione avvisa
- le consegne del gioco sono scritte allo stesso modo in `scene/consegne.scena` (`generatore/scena_gioco.mjs`)
- voci: `generatore/voce_nuova.py it|en` (servono `OPENROUTER_API_KEY` e `TOUR_TMP` nell'ambiente, mai nei file). Scrive `web/tour/` e i tempi veri in `web/data/tour-nuovo.json` e `tour-nuovo.en.json`
- ancore: ogni lettura ha i suoi tempi; le coppie «secondo vero, secondo di progetto» registrate nei file qui sopra, lette da `web/src/ancore.js`, tengono la camera al passo con la voce
- musica con `generatore/musica.py`; suoni di mare e legno in `web/suoni/mare/`, con le fonti in `FONTI.md` della stessa cartella
- `scena.html?prova=1` mostra il tour senza voce; `scena.html?tour=vecchio` fa ripartire quello precedente, di tredici tappe (`generatore/copione.json`, `voce.py`, `web/src/tour.js`)

## Portali scolpiti

- In `generatore/citta.py`, `SEDI` associa il centro di ogni battente a un incasso.
  `maglia.py` interrompe il paramento e omette la ghiera generica. Cambiare queste
  coordinate richiede la rigenerazione della città e il riallineamento dei vani in
  `web/src/portali.js`. I numeri civici non sono coordinate della pianta storica.
- `generatore/blender/portali.py` costruisce cinque telai con le imbotti in metri
  e converte le mappe di spostamento in geometria. `costruisci.sh` usa Blender
  (provato con 5.2, variabile `BLENDER` per il percorso) se la cache è assente
  o superata. In `generatore/cache` restano il file Blender e il GLB originale.
  `generatore/portali.mjs` comprime il modello per il visore con Meshopt.
- Viste di verifica in `scena.html?portale=richermo&v=0&lang=it`.
  Valori possibili: `richermo`, `undici`, `arco`, `tredici`, `sacco`.
  Il portale seicentesco `sacco` compare solo nella propria anteprima.
  `&scorcio` mostra la profondità del vano, `&dettaglio` aggiunge una luce
  di ispezione per vedere il fregio di lato.
- Per aggiornare le coordinate moderne scaricare il file [INDIR_LIGU](https://anncsu.open.agenziaentrate.gov.it/age-inspire/opendata/anncsu/getds.php?INDIR_LIGU)
  ed usare il Python del generatore per eseguire `"$PY" strumenti/civici_portali.py percorso/indirizzi.zip`.
  La tabella di partenza è in `riferimenti/portali.md`.
  I campi di proiezione usano `lontano.geo` e precedono l’adattamento alla viabilità
  storica. Verificare sempre posizione, lato della strada e numerazione.
