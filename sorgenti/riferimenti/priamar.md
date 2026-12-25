# La parete del Priamar nel 1525

Il fronte a mare è una ricostruzione interpretativa. Le opere militari e portuali rendono impossibile ricavarne il profilo cinquecentesco dalla sola [vista 3D attuale](https://www.google.com/maps/@44.3012998,8.4844892,279a,35y,39.42t/data=!3m1!1e3). La quota del pianoro e le fondazioni seguono il terreno della scena.

## Riferimenti visivi

- [Società Savonese di Storia Patria, vol. XXX, 1959, p. 11 del PDF](https://www.storiapatriasavona.it/storiapatria/wp-content/uploads/2021/05/SSSP-30-1959.pdf#page=11). Lo studio mette in relazione la scarpata del Priamar con gli affioramenti di gneiss biotitici lungo la costa verso Albissola.
- [Madonnetta, galleria iLiguria](https://www.iliguria.net/albissola-marina-lo-scoglio-della-madonnetta/). Nella [vista frontale](https://www.iliguria.net/wp-content/uploads/2012/12/iliguria_la_madonnetta_005.jpg) e in quella [dalla spiaggia](https://www.iliguria.net/wp-content/uploads/2012/12/iliguria_la_madonnetta_004.jpg) si distinguono lastre ripide, fessure oblique e una stretta fascia scura a pelo d’acqua. La luce molto calda limita il confronto cromatico. La composizione esatta del singolo scoglio resta incerta.
- [Falesia di Valloria, SGG, pp. 1–2](https://www.sggconsult.it/schede/progettazione-geotecnica/Falesia%20Valloria.pdf). Grigi, ossidazione bruna localizzata e fratture secondarie. La rete di protezione è moderna.
- [Relazione paesaggistica, figg. 4.2 e 4.6, pp. 20 e 23](https://www.uominiliberi.eu/wp-content/uploads/2021/01/ire.pdf#page=20). Dimensioni e colori diversi dei massi sull’arenile della Margonara. La scarpata del terrapieno è artificiale.

## Riproduzione

La geometria è generata da `generatore/roccia.py`. Direzioni e spaziature dei giunti sono scelte visive, senza misure di giacitura sul sito. Le facce esposte sono assemblate in `generatore/scogli.py` e mantengono le coordinate UV delle scansioni. Le immagini storiche e le fotografie di Albissola servono solo da riferimento.

Il [confronto](../anteprime/priamar/confronto.html) usa la camera a (-75, 6, 85) verso (0, 10, 0), campo verticale 34°, ora 15 della simulazione.

## Asset utilizzati

I tre modelli sono distribuiti con [licenza CC0 di Poly Haven](https://polyhaven.com/license).

| Modello | Autori | Impiego |
| --- | --- | --- |
| [Mountainside](https://polyhaven.com/a/mountainside) | Dario Barresi, fotografia e Rico Cilliers, elaborazione | Fronti inclinati sotto il pianoro |
| [Rock Face 02](https://polyhaven.com/a/rock_face_02) | Dario Barresi e Rico Cilliers | Speroni al piede della rupe |
| [Boulder 01](https://polyhaven.com/a/boulder_01) | Rico Cilliers | Massi sul bagnasciuga |

Sono analoghi visivi adattati alla topografia della scena. Le scansioni non documentano il Priamar storico. In particolare, la distanza degli speroni dal piede e le loro inclinazioni sono interpretative.

## Rigenerazione

Le geometrie semplificate sono incluse in `riferimenti/priamar/scansioni`. Ogni file mesh ha un conteggio uint32, otto float32 per vertice (posizione, normale e UV), poi indici uint32 in triangoli, tutto little endian. La conversione da glTF 2K conserva le coordinate UV. I modelli ridotti contano rispettivamente 10.798, 5.299 e 830 triangoli.

`generatore/scogli.py` posiziona le scansioni e ricalcola le normali dopo la deformazione. `generatore/roccia.py` genera il raccordo con i terreni. `generatore/lod.mjs` semplifica questo nucleo prima di creare le celle. La procedura ordinaria di generazione della scena include tutti i passaggi.

`web/src/materiali.js` usa le mappe di colore, normali OpenGL e rugosità (canale verde ARM) delle scansioni. Si applica il profilo di bagnatura comune alle altre rocce. Le mappe sono in `web/tex` e le copie leggere in `web/tex/m`. La vecchia procedura gneiss non è attiva.
