# Filmato di presentazione del gioco

I programmi con cui è stato fatto `film/gioco-1080.mp4` (32 secondi, 1920×1080, 30 quadri al secondo). Le riprese sono girate col motore del gioco, un quadro alla volta.

La storia: alba sulla Torretta, il protagonista si tira su il cappuccio e si tuffa; scala la torre del Brandale; passa su una corda tra due tetti; la camera corre nei vicoli e risale; rincorsa e salto in controluce davanti alla cattedrale; il profilo della città diventa il logo.

- `riprese/`: le sei riprese (tuffo, Brandale, corda, vicolo, corsa, salto finale). Si parte da `RIGIRA.md`; `quadri.txt` elenca i quadri usati. `motore_filmato.js.gz` è l'`app.js` usato per girare: ha qualche ritocco in più rispetto al gioco (`PIATTO` in `RIGIRA.md`).
- `montaggio/`: `quadri.py` mette in fila i quadri e dà la tinta al tramonto, `monta.py` disegna la linea e le lettere del logo e unisce la musica. `scrive.py` e `fine.py` contengono il disegno del logo.

Sono conservati come sono stati usati: le cartelle scritte dentro gli script (`web2/`, `prove12/q`, `consegna12/`, `foto/fine/`) sono quelle del banco di lavoro e vanno ricreate o cambiate. Non ci sono i quadri né il brano musicale, generato con Google Lyria.
