# Il linguaggio delle scene

`tour.scena` è il copione del tour con la regia scritta accanto alle frasi. Per cambiare il tour si cambia questo file e si lancia `./costruisci.sh`; per controllarlo soltanto, `node generatore/scena.mjs --controlla`. Gli errori dicono file e riga.

La regola di base: **quello che accade si scrive dove accade**. Niente secondi dall'inizio del tour: ogni istante si conta dalla frase che precede, in secondi di progetto. Italiano e inglese hanno voci di durata diversa, e il programma adatta i movimenti da solo.

## Un capitolo

```
capitolo n3_brandale
titolo Le torri e le piazze | Towers and squares
nota Ipotesi: altezze delle torri, banchi, logge
durata 40        # secondi previsti; se il testo è più lungo si allunga
attacco 2        # secondi di sola immagine prima della voce
pausa 1.6        # pausa massima fra i capoversi (facoltativa)
vicina 7         # visita guidata da aprire se ci si ferma qui
```

## Il testo

Un capoverso comincia con il suo grado di certezza: `documentato`, `studiosi`, `ipotesi`, oppure `libero` (nessun bollino). Poi una riga per sottotitolo, con l'inglese accanto; se le due lingue si spezzano in punti diversi, le righe inglesi si mettono sotto, da sole.

```
documentato
  «Sotto i suoi archi si gioca a carte e a dadi.» | “Beneath its arches they play at cards and dice.”
```

Se cambia una frase vanno rifatte anche le voci: `generatore/voce_nuova.py it n3_brandale` con `RIFAI=1`, e lo stesso con `en`.

## Le riprese

Una ripresa comincia con la frase che la segue. La prima si scrive prima del testo.

```
  ripresa
    camera 82.6 8.3 -325.3 > 79.4 8.05 -326.1      # la camera passa per questi punti
    guarda 76.6 6.95 -326.75
    ora 9.4                                         # ora del giorno; 9.4 > 10 per farla scorrere
    zoom 1.05 > 1.35
```

- Un punto è `est quota sud` in metri; dentro la cattedrale `duomo(27 1.4 2.95)` = avanti lungo la navata, di lato, altezza dal pavimento.
- Regolazioni, tutte facoltative, un valore o `da > a`: `zoom`, `fuoco` (sfocato), `esposizione`, `caldo`, `colore`, `contrasto`, `vignetta`, `grana`, `nebbia`, `polvere`, `mano` (tremolio), `rollio`, `luce_sala`.
- `stile freddo contrasto 1.08; vignetta 0.48` in cima al file dà un nome a un gruppo di regolazioni; poi `ripresa stile freddo`.
- Dopo `ripresa`, separati da virgole: `dalla nave` (punti contati dalla caracca), `volo NOME`, `senza stacco` (continua il volo del capitolo prima), `dopo 0.4` (secondi dopo la fine della voce).

## I voli

Un volo è un solo movimento lungo più riprese, anche a cavallo di due capitoli. `zero NOME` sta nel capitolo principale; i punti si scrivono sotto le frasi:

```
  «Poi si alzano gli occhi, ed ecco Santa Maria: la cattedrale di Savona.» | “…”
    +1.4 salita: camera -25 27.3 -31.4 guarda -17.8 27.2 -20
    +2 sole 15.3
    +0.5 abbaglio 0.12
```

`sole` è l'ora del giorno e `abbaglio` l'esposizione, durante il volo `salita`; `+2.2 campane 1` dice quanto sono vicine le campane di Santa Maria (0 mute, 0.2 lontane oltre i tetti, 1 sul sagrato). `+2 gabbiani 0.4` fa sentire i gabbiani (0 muti). `+2 slancio 1` dà il senso della corsa: il campo si allarga e i margini si sfocano, come nello scatto del gioco (0 = niente). `+4.7 targa Colombo quota 5 contorno 103.5 -439, 141.5 -429, …` accende il contorno e il nome di una piazza; `+8 via le targhe` li spegne.

## Le consegne del gioco

`consegne.scena` contiene chi affida, chi riceve e che cosa si dicono.

```
consegna pane
cosa Pane per la taverna | Bread for the tavern
bottega Fornaio | Baker
sporta 80%                                             # quanto si gonfia la sporta: vuota, piena o una percentuale
da popolana: Bianchina, fornaia | Bianchina, baker      # popolana = tipo di figura (TIPI in web/src/gente.js)
  chiama «…» | “…”                                      # facoltativo, tre righe: quello che grida da lontano. Lo usa solo Caterina: le prime due quando si arriva sul tetto della cattedrale, la terza se poi ci si perde per strada
  «…» | “…”                                             # l'ultima battuta fa la proposta
a popolano: Oberto, oste | Oberto, innkeeper
  in tempo «…» | “…”
  tardi «…» | “…”
  «…» | “…”                                             # se ha altro da dire; si puo' anche togliere
```

Una consegna nuova ha bisogno anche di un posto in città, in `generatore/consegne.py`.

## Che cosa non fa

Non ha calcoli, cicli né condizioni: se serve un comportamento nuovo si scrive in JavaScript e gli si dà un nome qui. Il compilatore controlla nomi, numeri, ordine degli istanti e traduzioni mancanti; urti e salti della camera si controllano facendo girare il tour.
