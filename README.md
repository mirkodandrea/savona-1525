# Savona, 1525

![Savona 1525: il profilo del Priamàr con la cattedrale, visto dal mare](logo/banner.png)

Ricostruzione 3D di Savona intorno al 1525, prima della distruzione della cattedrale di Santa Maria sul Priamàr, con tour narrato in italiano e in inglese. Presentazione e filmato: https://mirkodandrea.github.io/savona-1525/ · Scena 3D: https://mirkodandrea.github.io/savona-1525/scena.html

È ricavata da documenti storici per quanto possibile; i dettagli mancanti sono immaginati. Fonti storiche, crediti e ipotesi sono in [FONTI.md](FONTI.md) e nel pannello "Fonti" del sito. La voce narrante è sintetica. Le pareti rocciose del Priamàr sono ricavate da scansioni di [Poly Haven](https://polyhaven.com) (CC0) di Dario Barresi e Rico Cilliers.

> **Fatto con agenti AI.** Tutto il lavoro è stato realizzato da agenti di intelligenza artificiale, soprattutto Claude (Anthropic) e Codex (OpenAI), sotto la direzione di una persona che ha scelto, provato e corretto: ricerca delle fonti, codice, modelli, immagini, testi, traduzione, musica e voci. Fanno eccezione i materiali di altri autori, come foto, scansioni e registrazioni, citati in [FONTI.md](FONTI.md). Le fonti sono indicate per poterle controllare, ma nessuno storico ha rivisto l'insieme: possono esserci errori, e non va usato come fonte storica.

## Il tour

Otto capitoli in circa sei minuti, in italiano e in inglese, lungo una giornata della primavera del 1525: una caracca entra in porto, poi vengono piazza Colombo, il Brandale, il sagrato di marmo, l'interno della cattedrale e la loggia sul mare; si chiude con il racconto della distruzione e il ritorno. I sottotitoli segnano ciò che è documentato, ciò che sostengono gli studiosi e ciò che è un'ipotesi. Si può interrompere e girare per conto proprio: in volo, a piedi, o con la mappa, dove un clic porta sul posto. Camminando compaiono i nomi delle vie attestati negli atti del tempo.

## Modalità gioco

Il gioco ha una pagina sua, https://mirkodandrea.github.io/savona-1525/gioco.html: si entra in una città abitata, gente con mestieri, case e orari, e un personaggio da guidare con tastiera, gamepad o tocco. Si corre, si salta da un tetto all'altro, ci si arrampica sugli appigli dei muri, si usano corde, pali, stanghe e una quarantina abbondante di scale a pioli, e si fanno consegne per botteghe, banchi e conventi. Dove girano le rondini c'è una torre: dalla cima si disegna quella parte della mappa, e si scende con una fune o con un tuffo nel fieno. Le consegne delle zone già scoperte si possono fare nell'ordine che si vuole. La bussola gira con lo sguardo; la mappa grande si sposta e si ingrandisce anche dal gamepad, e ci si può mettere un segnaposto. Le partite, tre, si salvano da sole nel browser; «Nuovo gioco» occupa un posto libero. Il sole intanto fa il suo giro.

## Caricamento

La città arriva a pezzi, prima quelli vicini. Alla seconda visita i file già scaricati vengono dal browser, e il sito si apre anche senza rete. Serve un browser con WebGL 2.

## Filmato

Il filmato di sfondo si rigira da solo con `strumenti/gira.mjs` (Chrome, `npm i playwright-core`) e si monta con `strumenti/monta.sh` (ffmpeg).

## Novità della 2.8

- Una nuova apertura del gioco: un ragazzo appena arrivato per nave scrive la prima pagina del suo diario, una gazza glielo ruba e un gabbiano glielo fa cadere sul tetto della cattedrale. Si sale a riprenderlo, e così si impara ad arrampicarsi.
- Il diario si chiude con un tasto, un clic o un tocco. Dentro ci sono gli schizzi del viaggio, e la mappa si disegna sulle sue pagine.
- Bande nere da cinema in tutte le scene, che spariscono quando torna il controllo.
- Caterina, la prima persona che chiede una consegna, è rimodellata; i passanti camminano, stanno fermi e parlano in modo più naturale.
- I suggerimenti compaiono al momento giusto e si adattano a tastiera, gamepad e tocco.
- Il tuffo nel fieno si spiega con un consiglio sul ciglio, senza più togliere i comandi.

## Sorgenti

La cartella [`sorgenti/`](sorgenti/) ha la stessa struttura del progetto. Resta nel repository ma non viene pubblicata sul sito.

- `web/src/` il codice del visore e del gioco, con le pagine `web/*.html` e `web/sw.js`.
- `generatore/` la geometria procedurale in Python e gli script che ricavano il resto (vie, passi, scale, corde, consegne, mappa, voci, musica), con le immagini generate che usano.
- `scene/` il copione e la regia del tour e le consegne del gioco, in file di testo (guida in `scene/LEGGIMI.md`).
- `nave/` la caracca del tour.
- `strumenti/` filmato, montaggio e prove.
- `filmato/` le riprese e il montaggio del filmato di presentazione del gioco.
- `ricerca/` e `riferimenti/` appunti sulle fonti, ritagli delle foto, scansioni delle rocce.
- `LEGGIMI.md` spiega com'è fatto il progetto pezzo per pezzo; `costruisci.sh`, `genera.sh` e `deriva.sh` sono gli script di costruzione.

I ritagli in `riferimenti/derivate/` vengono da foto di Wikimedia Commons: autore e licenza di ciascuno sono nel file `crediti.json` accanto, e quelli da foto CC BY-SA restano CC BY-SA. I contorni delle isole usati in `generatore/lontano.py` e i punti di controllo in `ricerca/vie_piazze.json` vengono da © OpenStreetMap contributors.

### Ricompilare la pagina

Servono Node e Python 3. I modelli, le texture, i suoni e il filmato sono quelli già nella radice del repository. Partendo dalla radice:

```sh
cp -R data tex suoni film tour logo sorgenti/web/
cd sorgenti
npm install --no-save three@0.188.0 n8ao@2.1.2 postprocessing@6.39.6 three-mesh-bvh@0.10.1 esbuild@0.28.2
export NM="$PWD/node_modules" NODE_PATH="$PWD/node_modules"
cd web
node ../generatore/scena.mjs && node ../generatore/scena_gioco.mjs
"$NM/.bin/esbuild" src/operaio.js --bundle --format=esm --minify --outfile=operaio.js
"$NM/.bin/esbuild" src/main.js --bundle --format=esm --minify --outfile=app.js
"$NM/.bin/esbuild" src/variabili.css src/interfaccia.css --minify --target=chrome105,safari15.4,firefox121 --outdir=.
python3 ../generatore/pagine.py scena.html gioco.html
python3 -m http.server 8525
```

Poi si apre http://localhost:8525.

### Che cosa manca

`costruisci.sh` intero, `genera.sh` e `deriva.sh` rifanno anche modelli e dati, e da un clone pulito non arrivano in fondo. Non sono pubblicati:

- la cache della generazione, compresi i modelli `.glb` e il rilievo del terreno (`dem.npz`) e dell'orizzonte (`generatore/geo/lontano.npz`);
- i file generati `.npz`, `.glb`, `.blend` (piante scansionate, botteghe e insegne di Blender, caracca);
- le foto originali di `riferimenti/foto/` (restano l'elenco e gli indirizzi in `crediti.json`) e le immagini di studio di `ricerca/`;
- il modello originale dei cani, di [FeralMotion](https://feralmotion.itch.io/labrador);
- i materiali di terzi da scaricare a parte: scansioni di [Poly Haven](https://polyhaven.com), catture di movimento della [Carnegie Mellon](http://mocap.cs.cmu.edu), movimenti di Quaternius, pezzi di MakeHuman per i corpi.

Le voci del tour si rifanno solo con una chiave propria del servizio di sintesi, passata nell'ambiente.

## Come contribuire

Il contributo più utile è correggere la storia: un edificio al posto sbagliato, un nome di via, una data, una fonte che non conosciamo.

- **Segnalare un errore**: apri una [segnalazione](https://github.com/mirkodandrea/savona-1525/issues) e scrivi dove si vede (il luogo, la tappa del tour o un'immagine), che cosa non torna e da quale fonte risulta: titolo, pagina, collegamento se c'è. Per un difetto tecnico aggiungi browser, sistema e scheda video.
- **Proporre una modifica**: lavora sui file in `sorgenti/`, non su quelli compilati nella radice come `app.js`, e apri una pull request. I testi e le inquadrature del tour stanno in `sorgenti/scene/`. Per provare la pagina vedi [Ricompilare la pagina](#ricompilare-la-pagina). Per un cambiamento grande conviene parlarne prima in una segnalazione.
- **Dire quanto è certo**: ogni aggiunta storica deve dire se è documentata, sostenuta dagli studiosi o ipotizzata.
- **Immagini, suoni e modelli**: solo se sono tuoi o hanno una licenza libera, con autore, collegamento e licenza.
- **Agenti AI**: si possono usare; scrivilo nella pull request e controlla di persona fonti e risultato.

Chi contribuisce accetta che il codice sia distribuito con licenza MIT e gli altri contenuti con CC BY 4.0.

## Licenze

- **Codice**: licenza MIT, testo in [LICENSE](LICENSE). Vale per i programmi in `sorgenti/` e `strumenti/`, per le pagine, i fogli di stile e gli script del sito.
- **Contenuti nostri**: [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/deed.it), testo in [LICENSE-CC-BY-4.0.txt](LICENSE-CC-BY-4.0.txt). Vale per testi, copione, voci, musica, immagini, filmato e modelli fatti per questo progetto. Si possono riusare e modificare citando "Savona, 1525 di mirkodandrea", con il collegamento a questa pagina e l'indicazione delle modifiche.
- **Eccezione, la musica del filmato del gioco** (`film/gioco-*.mp4`): è generata con Google Lyria ed è esclusa dalla CC BY 4.0.
- **Eccezione, i cani**: `data/animali.*` e `tex/animali/` (in `sorgenti/`, quando ci sono, `web/data/animali.*` e `web/tex/animali/`) derivano da un modello di [FeralMotion](https://feralmotion.itch.io/labrador). Restano sotto la licenza dell'autore, **sono esclusi dalla CC BY 4.0** e non vanno estratti né ridistribuiti.
- **Materiali di altri**: restano sotto la loro licenza, elencata con gli autori in [FONTI.md](FONTI.md) e nei file `crediti.json` di `sorgenti/riferimenti/`. In particolare le immagini ricavate da foto CC BY-SA (coro, pulpito) restano CC BY-SA, e i dati di OpenStreetMap sono sotto [ODbL](https://www.openstreetmap.org/copyright).
- **Librerie** dentro `app.js` e `operaio.js`: three.js e three-mesh-bvh (MIT), postprocessing (Zlib), n8ao (CC0).
