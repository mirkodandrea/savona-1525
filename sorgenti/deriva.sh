#!/bin/bash
# Tutto cio' che si ricava dalla citta' gia' costruita: nomi delle vie, usura degli intonaci, griglia dei passi, scale a pioli, consegne, corde e stanghe, mappa a penna. Lo chiama genera.sh; da solo serve dopo un ritocco al visore.
# PY e NM come in genera.sh; PW = index.mjs di playwright-core (se manca si cerca fra i moduli di node)
set -e; cd "$(dirname "$0")"; export SAVONA_TMP="${SAVONA_TMP:-$PWD/generatore/cache}"; V="$SAVONA_TMP/veduta"; mkdir -p "$V"
"$PY" generatore/toponimi.py; "$PY" generatore/usura.py; ./costruisci.sh > /dev/null
SENZA_FIENO=1 node generatore/persone/griglia.mjs $PW > /dev/null; node generatore/persone/covoni.mjs $PW
node generatore/persone/scale.mjs $PW      # scale a pioli: prima della griglia definitiva, che ci gira attorno
node generatore/persone/griglia.mjs $PW > "$SAVONA_TMP/griglia.txt"; tail -1 "$SAVONA_TMP/griglia.txt" | cut -c1-300; "$PY" generatore/consegne.py; ./costruisci.sh
node generatore/persone/corde.mjs $PW & c=$!; ( node generatore/veduta.mjs "$V" $PW && "$PY" generatore/veduta.py "$V" web/tex/mappa ) & v=$!; wait $c; wait $v; rm -f "$V"/*.bin
./costruisci.sh; echo "derivati pronti"
