# Girare tutto a 1920x1080

Da `montaggio/` (serve `web2/` cosi' com'e' ora, porta 8551 libera):

```
python3 -m http.server 8551 --directory web2 >/dev/null 2>&1 & SRV=$!
consegna12/gira_tutto.sh $PWD/fotogrammi1080 $PWD/fotogrammi4k
kill $SRV
```

Le due cartelle (quadri 1080 e originali 3840x2160) vanno date con percorso assoluto; lo script non cancella niente. `GRUPPI="corsa8 fin8"` davanti al comando gira solo quelle. I nomi e i numeri dei quadri sono gli stessi di `quadri.txt`: per montare basta cambiare la cartella. La tinta si applica in montaggio.
Una sola pagina di gioco per volta. Una ripresa sola: `consegna12/gira.sh fin8 --w 1920 --h 1080 --esce /percorso/assoluto`. `vic6` va girata da sola, o cambia la gente.

## Tempi

Misurati a scala 2: da 29 a 62 s per ripresa, piu' la riduzione. Tutto: circa 6 minuti per 952 quadri; 0,9 GB di quadri 1080 e 4,1 GB di originali 4K.
Scala 2: `apri.mjs` aggiunge `?dpr=2`, altrimenti il gioco si ferma a 1,5. Confronto con la scala 1: `node sfarfallio.mjs`.
Un solo quadro: `node gira.mjs --solo fin8 --w 1920 --h 1080 --quadro 70 --esce /percorso`; un tratto: `--da 90 --a 134`.

## File

- posa finale: `finale.js` (macchina, tempo, luce, tracolla con `ACCOSTA`), `mani.js` (`SALTOMANI`: chiavi del braccio davanti in `VIAMANO`); velocita' residua dopo la frenata: `rc` corpo, `rq` falcata, `rw` stoffa, borsa e bandiere; `node registra.mjs traccia.js` stampa i pixel per quadro
- corsa: `corsa.js`, `corsa_pose.js`; tuffo `tuffo.js`; Brandale `brandale.js`; corda `corda.js`; vicolo `vicolo.js`, `tracciato.js`
- gonna sotto la borsa: `LARGA` in `corsa.js` (metri oltre il bordo; 0 = come nel gioco)
- `node verifica.mjs`: quadri mancanti, doppi, neri, confronto coi 640x360 e coi percorsi
- controlli: `./vedi.sh a` (server acceso) scrive le pose e stampa la velocita' di ogni articolazione; `node cuci.mjs` confronta le pose ai due lati del taglio; `node foglio.mjs` rifa' il foglio; `python3 provino.py` il provino
- ritocchi solo per il filmato in `web2/app.js`, spenti altrove: `PIATTO.x` = capo nascosto sotto il cappuccio (`brandale.js`), `PIATTO.y` = camicia rientrata all'ascella (`tuffo.js`)
