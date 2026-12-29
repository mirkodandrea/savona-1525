# La Pancalda a Lavagnola

**Per la scena del 1525 propongo il grado I, ricostruzione ipotetica.** Una villa rurale con torre in questo sito è compatibile con la datazione ampia del catalogo. Manca una prova della sua esistenza e della sua forma in quell'anno. Eviterei di presentarla come casa già abitata da Leon Pancaldo o di raffigurarlo qui.

## Identificazione e cronologia

- Il [Catalogo generale dei Beni Culturali, scheda A 0700112355](https://catalogo.beniculturali.it/detail/ArchitecturalOrLandscapeHeritage/0700112355) registra la **Casa con torre «La Pancalda»**, villa padronale a Savona in corso Agostino Ricci 265r. Altre denominazioni sono villa La Pancalda, villa torre detta la Pancalda e Casa Torre La Pancalda. La casa urbana in Scarzeria, la villa di Roviasca e la Torre della Quarda al porto sono edifici distinti.
- La [scheda completa ICCD, pp. 1–3](https://sigecweb.beniculturali.it/sigec/item/print/ICCD13646628) inquadra la costruzione nel Rinascimento e registra estremi approssimativi nella prima e nella seconda metà del XVI secolo. Non distingue la data della torre da quella del corpo abitativo. La [guida ANA, p. 29](https://www.anasavona.it/wp-content/uploads/2019/08/GUIDA-RADUNO-1%C2%B0-RGPT..pdf#page=29) accenna anche alla metà del XII secolo, senza una dimostrazione stratigrafica. Non basta per retrodatare il complesso.
- Il [Dizionario Biografico degli Italiani, voce «Pancaldo, Leone»](https://www.treccani.it/enciclopedia/leone-pancaldo_%28Dizionario-Biografico%29/) colloca il rientro a Lisbona nel 1526, il possibile ritorno a Savona a fine 1527 e l'eventuale acquisto della villa fra il 1532 e l'aprile 1535. La data di acquisto resterebbe distinta da quella di costruzione.
- Furio Ciciliot, [*Leon Pancaldo. Da Magellano a Buenos Aires*, Sabatelli, 2012, pp. 99–101](https://www.storiapatriasavona.it/storiapatria/wp-content/uploads/2019/09/Da-Magellano-a-Buenos-Aires.pdf#page=99), riferisce una vendita nel 1549 da Bernardo Grasso, procuratore dei Pancaldo, a Vincenzo Negro. L'autore non ha reperito l'atto originale e rinvia a un manoscritto seicentesco edito da Agostino Bruno, *Storia di Savona*, 1901, pp. 107–112. [Alle pp. 116–117](https://www.storiapatriasavona.it/storiapatria/wp-content/uploads/2019/09/Da-Magellano-a-Buenos-Aires.pdf#page=116) discute anche i dubbi sull'effettiva residenza nella villa. Nessuna base per collocare qui gli affreschi celebrativi del navigatore nel 1525.
- L'ICCD, p. 3, registra un crollo nel 1963 senza precisare il volume interessato e un provvedimento di tutela del 2 settembre 1996. L'[ANA, guida al 22º raduno, p. 8](https://www.anasavona.it/wp-content/uploads/2019/08/GUIDA-RADUNO-1%C2%B0-RGPT..pdf#page=8) documenta acquisto nel 2012, restauri e inaugurazione della sede nel 2017.

## Dove collocarla

Sponda destra del Letimbro presso la confluenza del Lavanestro, quartiere di Lavagnola. La guida ANA, pp. 29 e 31, conferma località e civico 265/R. L'ICCD indica circa 50 m dal Letimbro e il foglio catastale 54 del 1979.

| Riferimento | Risultato |
| --- | --- |
| [Punto fisico ICCD](https://sigecweb.beniculturali.it/sigec/item/print/ICCD13646628#page=1) | WGS84 **44.318962053° N, 8.4681236529° E**, ricavato da ortofoto 2006 senza sopralluogo. Le cifre riportano il dato originale, senza precisione topografica garantita. |
| [Impronta OpenStreetMap](https://www.openstreetmap.org/way/763303575) | Way 763303575, [versione 5](https://www.openstreetmap.org/way/763303575/history/5), etichettata Casa Torre La Pancalda. Il punto ICCD cade dentro il poligono. L'impronta riguarda l'insieme attuale e non separa la torre. |
| [Indirizzario ANNCSU](https://www.anncsu.gov.it/it/consultazione-dellarchivio/open-data/index.html) | Nel file INDIR_LIGU_20261201 il civico ordinario 265 è circa 98 m a nordovest del punto ICCD. Il 265 rosso non risulta. Usare il punto fisico ICCD. |
| [Trasformazione locale](../generatore/lontano.py) | `lontano.geo(44.318962053, 8.4681236529)` restituisce **x = −905,40 m, z = −1829,05 m**. La stima di `lontano.quota(x, z)` è 17,14 m. Verificare la quota finale sulla superficie triangolata prima della posa. |

Calcolo di controllo sull'impronta OSM trasformata con la stessa funzione. Area in scena circa 358 m², rettangolo minimo di ingombro circa 35,2 × 13,1 m, fronte rettilineo più lungo circa 33 m, parallelo al vettore (0,81, 0,59) in x,z. Le rientranze del perimetro moderno invitano a tenere separati i corpi. Queste misure non sono dimensioni storiche. Il punto ICCD non individua l'asse della torre.

Il centro convenzionale di Lavagnola in [paesi.py](../generatore/paesi.py) dista circa 329 m, oltre il raggio di 120 m del nucleo procedurale. Collocare la villa separatamente nel paesaggio lontano. Controllare suolo, vegetazione e corso d'acqua prima di fissare la sagoma.

## Riferimenti visivi e indicazioni per la geometria

| Elemento | Evidenza | Indicazione per una prova |
| --- | --- | --- |
| Torre | [Fotografia in bianco e nero di Ciciliot, p. 99](https://www.storiapatriasavona.it/storiapatria/wp-content/uploads/2019/09/Da-Magellano-a-Buenos-Aires.pdf#page=99) | Fusto quadrangolare massiccio, fori piccoli e radi. Sul prospetto più leggibile si contano sette archetti in ombra sotto la sporgenza sommitale. Modellare mensole e archi rientranti in mattoni. Il parapetto appare pieno e continuo. Nessuna merlatura libera visibile su questo lato. |
| Villa | [Guida ANA, foto alle pp. 8 e 29](https://www.anasavona.it/wp-content/uploads/2019/08/GUIDA-RADUNO-1%C2%B0-RGPT..pdf#page=8) | Corpo basso intonacato chiaro su due livelli visibili, torre che emerge dietro il filo anteriore e volume a falda laterale. Usare le viste per i rapporti tra masse. Infissi, persiane, sistemazione del tetto e accessori moderni non documentano il Cinquecento. |
| Materiali | ICCD, pp. 2–3 | Pianta rettangolare, muratura in pietra e mattone, legno e lastre d'ardesia per la copertura. Sono attestati anche solaio e volte lunettate a botte e a schifo. La scheda non assegna le coperture ai singoli corpi. |
| Dettaglio mancante | ICCD, p. 3, allegati | Per fissare l'ingombro della torre e i lati nascosti, cercare presso SABAPGE il positivo b/n del 1996 **0700112355_fta50711**, l'estratto catastale e il fascicolo del vincolo. Non sono state reperite piante quotate, sezioni o vedute datate 1525. |

La prima prova dovrebbe mantenere indipendenti torre, volume residenziale e ala laterale. Altezza assoluta, falde originarie, bucature e presenza dell'ala prima del 1525 restano ipotesi. La fotografia della torre permette di ricostruire il ritmo del coronamento senza aggiungere elementi araldici o apparati difensivi di fantasia.

## Crediti e riuso

I metadati MiC sono [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). Cartografia © contributori OpenStreetMap, [ODbL](https://www.openstreetmap.org/copyright). Le foto di Ciciliot e ANA e gli allegati fotografici della Soprintendenza sono riferimenti di studio, senza licenza libera verificata per il riuso. Nessuna immagine è stata incorporata. Prima di inserire il modello aggiornare FONTI.md indicando l'incertezza cronologica e gli eventuali dati cartografici utilizzati.
