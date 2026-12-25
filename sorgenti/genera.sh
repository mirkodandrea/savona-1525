#!/bin/bash
# rigenera tutta la scena: PY = python con numpy, scipy, opencv, shapely; NM = node_modules (vedi costruisci.sh)
set -e; cd "$(dirname "$0")/generatore"; export SAVONA_TMP="${SAVONA_TMP:-$PWD/cache}"; mkdir -p "$SAVONA_TMP"
for i in $(seq 1 300); do mkdir "$SAVONA_TMP/in_corso" 2>/dev/null && break; sleep 1; done; trap 'rmdir "$SAVONA_TMP/in_corso" 2>/dev/null' EXIT   # una generazione per volta
"$PY" terreno.py; "$PY" monumenti.py & b=$!; "$PY" navi.py & c=$!; wait $b; "$PY" citta.py; wait $c   # citta.py legge gli edifici maggiori per non addossarvi le case
[ -n "$SENZA_LUCE" ] || "$PY" luce.py
"$PY" impacchetta.py; "$PY" arredo.py; "$PY" interni.py
"$PY" verde/piante.py; "$PY" verde/semina.py; "$NM/.bin/gltf-transform" meshopt "$SAVONA_TMP/orti.glb" ../web/data/orti.glb --level medium | tail -1      # orti, alberi, erbe (l'atlante delle foglie si rifa' solo a mano: verde/scarica.py e verde/atlante.py)
# livelli di dettaglio e compressione: restano nella cache, costruisci.sh ne fa le celle di mappa (celle.mjs)
mkdir -p "$SAVONA_TMP/lod"; for f in savona citta tetti; do ( node lod.mjs "$NM" "$SAVONA_TMP/$f.glb" "$SAVONA_TMP/lod/$f.glb" "$SAVONA_TMP/lod/lod_$f.json" ) & done; "$NM/.bin/gltf-transform" meshopt "$SAVONA_TMP/arredo.glb" ../web/data/arredo.glb --level medium | tail -1; node ../strumenti/arredo_lod.mjs "$NM" ../web/data/arredo.glb ../web/data/arredo_lod.bin | head -1; "$NM/.bin/gltf-transform" meshopt "$SAVONA_TMP/interni.glb" ../web/data/interni.glb --level medium | tail -1; wait
../costruisci.sh; [ -n "$SENZA_DERIVATI" ] || ../deriva.sh      # passi, consegne, corde e mappa seguono la citta'
