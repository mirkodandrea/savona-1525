# Caracca del tour

Prua +x, dritta +z, y in alto, galleggiamento a y=0, metri. Fonti e grado di certezza: `RIFERIMENTI.md`, «La caracca del tour».

1. `python nave/forme.py` (PY con numpy) scrive `forme.npz`: scafo a corsi (`Scafo`), cinte, puntoni, castelli, coperta, alberi, vele, manovre, barca. Misure e posizioni stanno in testa a ogni funzione.
2. `Blender -b --factory-startup -P nave/prepara.py` (5.2, circa 3 minuti): materiali, ombra di contatto nei colori dei vertici, `caracca.glb`, `caracca.blend`, anteprime. Con `-- prova` salta il file .blend e fa quattro viste rapide.
3. `NM=.../node_modules node nave/esporta.mjs`: WebP, quantizzazione e meshopt in `web/data/caracca.glb`.
4. `./costruisci.sh`.

Prove: `node nave/test.mjs` (assetto), `node nave/prova-glb.mjs` (modello pubblicato).

- `nave/tex/`: superfici di Codex a tono corretto (`tinte.py`). Il fasciame ha 8 corsi per ripetizione, con le giunte sulle giunte vere del modello.
- Materiali: `fasciame`, `Carena` (pece, col bagnato di `bagnato.mjs`), `trave`, `coperta`, `vela` (uv1.x = quanto sventola), `canapa` (uv = raggio e lunghezza), `ferro`, `corno`, `bandiera`.
- `web/src/pelle_nave.js`: ombra propria del sole, luce attraverso la tela, vele e fiamme che si muovono, corde mai piu' sottili di un pixel.
- `fisica.mjs`: galleggiamento su dieci campioni d'acqua, tre oscillatori smorzati a 60 Hz, sbandamento sottovento, barca al traino. Le vele sono bracciate per un vento dal giardinetto di dritta (`BRACCIO` in `forme.py`): se si cambia `vento` o la rotta in `tour_nuovo.js`, vanno riviste insieme.
- `web/src/onda.mjs`: baffo di prua, treni divergenti, scia e schiuma (`web/tex/schiuma.webp`). `svLargo` ripete la mezza larghezza dello scafo al galleggiamento.
