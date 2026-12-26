# Logo
Profilo del Priamàr con la cattedrale visto dal mare, da levante, ricavato dal modello; lettere disegnate in `logo.py`, nessun carattere con licenza.
Fondo nero, profilo e SAVONA bianchi, 1525 rosso (#d0202b), nessuna linea sotto.
- `sagoma.json.gz`: distanze lette dalla scena, un punto ogni 25 cm (`sagoma.mjs`, col gioco servito in locale: `node sagoma.mjs 90 1300 .25 r 190`)
- `PYTHONPATH=. python banner.py`: rifà `web/logo/banner.svg` e `web/logo/segno.svg` (fondo trasparente); servono numpy, scipy, Pillow e potrace
- `node png.mjs file.svg file.png 3000 1000`: immagine
- `PYTHONPATH=. python icona.py`: rifà `web/logo/icona.svg`, `icona-180.png` (dal profilo: campanile e rocca) e `condivisione.jpg` (1200x630, per og:image)
