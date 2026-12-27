# Guida per gli agenti — Savona 1525

Questo file è il punto di partenza per lavorare sul progetto. Leggilo prima di modificare codice o rigenerare asset.

## Struttura del repository

- **Radice (`/`)**: contiene il **sito pubblicato** (`index.html`, `scena.html`, `gioco.html`, `app.js`, `operaio.js`, `data/`, `tex/`, `suoni/`, `film/`, `tour/`, `logo/`). Non modificare direttamente questi file: vengono aggiornati dai sorgenti in fase di pubblicazione.
- **`sorgenti/`**: tutto il codice sorgente (non pubblicato sul sito).
  - `sorgenti/web/src/`: codice JavaScript del visore 3D, del tour e del gioco.
  - `sorgenti/generatore/`: script Python per geometria procedurale, personaggi, verde, luci e derivazione dati (`deriva.sh`).
  - `sorgenti/scene/`: copione e regia del tour (`tour.scena`) e delle consegne (`consegne.scena`).
  - `sorgenti/strumenti/`: script di test, filmato (`gira.mjs`, `monta.sh`) e verifica.
- **`.lavoro/`**: strumenti e archivi locali (esclusi da git). Contiene `amb.sh` per l'ambiente di build e `pubblica/` per portare i file compilati in radice. **Non pubblicare mai** `.lavoro/archivio/`.

## Mappa della documentazione

- [README.md](README.md): panoramica pubblica del progetto, funzionalità e istruzioni base di compilazione.
- [sorgenti/LEGGIMI.md](sorgenti/LEGGIMI.md): riferimento tecnico dettagliato di tutti i moduli in `sorgenti/` (generatore, derivati, celle, tour, scale, corde, verde).
- [DA_FARE.md](DA_FARE.md): stato attuale, difetti aperti, idee approvate e note operative (escluso dal repo pubblico).
- [LEZIONI.md](LEZIONI.md): lezioni apprese su animazioni, regia e strumenti di verifica (escluso dal repo pubblico).
- [playtest.md](playtest.md): note di playtest da verificare.
- [FONTI.md](FONTI.md): fonti storiche, licenze e crediti.

## Flusso di lavoro

### Branch e Git
- Lavora sul branch **`dev`** (non committare direttamente su `main`).
- `main` viene aggiornato per i rilasci; il sito si pubblica con un tag `v…`.
- File locali come `DA_FARE.md`, `LEZIONI.md`, `playtest.md`, `.lavoro/` e `videogame/` sono esclusi tramite `.gitignore` o `.git/info/exclude`.

### Compilazione e avvio locale
1. Carica l'ambiente e compila solo il visualizzatore/gioco JS:
   ```sh
   . .lavoro/amb.sh && cd sorgenti && ./costruisci.sh
   ```
2. Avvia il server locale per provare (`sorgenti/web`):
   ```sh
   python3 -m http.server 8525 -d sorgenti/web
   ```
3. Rigenerazione completa della geometria e dei dati (lenta, usare solo se cambiano modelli/coordinate):
   ```sh
   cd sorgenti && ./genera.sh
   ```
   Opzioni utili: `SENZA_DERIVATI=1` (salta `deriva.sh`, ~7 min), `SENZA_LUCE=1` (salta luce cattedrale, ~2 min).

### Portare le modifiche nella radice (pubblicazione)
Dalla cartella `.lavoro/pubblica`:
```sh
python3 verifica.py ../../sorgenti/web vivi_ora.json
python3 rinfresca.py
```
*(Ricorda di escludere `animazioni.html` e `lab.js` quando si pubblica.)*

## Regole importanti
- **Tour e copione:** se modifichi `sorgenti/scene/tour.scena`, controlla che resti allineato con `sorgenti/SAVONA_1525_COPIONE.md` (la build avvisa in caso di discrepanze).
- **Licenze e crediti:** se aggiungi asset esterni (texture, suoni, modelli), aggiorna `FONTI.md` e i rispettivi `crediti.json`.
- **Modifiche storiche:** ogni dettaglio storico o ipotesi va dichiarato; non inventare fonti.

## Discrepanze topografiche e storiche note (rispetto alla Savona reale del 1525)
- **Edifici superstiti assenti nel gioco:** Palazzo Della Rovere (Sangallo, via Pia), Cappella Sistina (1483), Palazzo della Giustizia (1303, tra Brandale ed Erbe), Porta del Bagno sulla Chiappinata.
- **Passaggi coperti:** Archivolto del Brandale e Archivolto dei Berrettai sono presenti come tracciati ma scoperti (manca la copertura sotto le case).
- **Piazze:** Piazza Colombo e Piazza delle Erbe sono disegnate come strade anziché piazze vere.
- **Georeferenziazione:** `geo(lat, lon)` in `sorgenti/generatore/lontano.py` ha uno scarto quadratico medio di ~7,0 m su 8 punti di controllo (dettagli in [sorgenti/ricerca/confronto.md](sorgenti/ricerca/confronto.md)).
