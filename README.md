# Savona, 1525

Ricostruzione 3D di Savona intorno al 1525, prima della distruzione della cattedrale di Santa Maria sul Priamàr, con tour narrato in italiano e in inglese. Presentazione e filmato: https://mirkodandrea.github.io/savona-1525/ · Scena 3D: https://mirkodandrea.github.io/savona-1525/scena.html

È ricavata da documenti storici per quanto possibile; i dettagli mancanti sono immaginati. Fonti storiche, crediti e ipotesi sono in [FONTI.md](FONTI.md) e nel pannello "Fonti" del sito. La voce narrante è sintetica. Le pareti rocciose del Priamàr sono ricavate da scansioni di [Poly Haven](https://polyhaven.com) (CC0) di Dario Barresi e Rico Cilliers.

## Il tour

Otto capitoli in circa sei minuti, in italiano e in inglese, lungo una giornata della primavera del 1525: una caracca entra in porto, poi vengono piazza Colombo, il Brandale, il sagrato di marmo, l'interno della cattedrale e la loggia sul mare; si chiude con il racconto della distruzione e il ritorno. I sottotitoli segnano ciò che è documentato, ciò che sostengono gli studiosi e ciò che è un'ipotesi. Si può interrompere e girare per conto proprio: in volo, a piedi, o con la mappa, dove un clic porta sul posto. Camminando compaiono i nomi delle vie attestati negli atti del tempo.

## Modalità gioco

Il gioco ha una pagina sua, https://mirkodandrea.github.io/savona-1525/gioco.html: si entra in una città abitata, gente con mestieri, case e orari, e un personaggio da guidare con tastiera, gamepad o tocco. Si corre, si salta da un tetto all'altro, ci si arrampica sugli appigli dei muri, si usano corde, pali, stanghe e una quarantina abbondante di scale a pioli, e si fanno consegne per botteghe, banchi e conventi. Dove girano gli uccelli c'è una torre: dalla cima si disegna quella parte della mappa, e si scende con una fune o con un tuffo nel fieno. Le partite, tre, si salvano da sole nel browser. Il sole intanto fa il suo giro.

## Caricamento

La città arriva a pezzi, prima quelli vicini. Alla seconda visita i file già scaricati vengono dal browser, e il sito si apre anche senza rete. Serve un browser con WebGL 2.

## Filmato

Il filmato di sfondo si rigira da solo con `strumenti/gira.mjs` (Chrome, `npm i playwright-core`) e si monta con `strumenti/monta.sh` (ffmpeg).
