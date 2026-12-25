#!/bin/bash
# il cappuccio che si alza (web/data/cappuccio.bin): stoffa simulata mentre scende, letta all'indietro da web/src/cappuccio.js. Va rifatto se cambia la maglia dell'eroe in gente.bin
set -e; Q="$(cd "$(dirname "$0")" && pwd)"; T="${SAVONA_TMP:-$Q/../../cache}/cappuccio"; mkdir -p "$T"; cd "$T"; export PYTHONPATH="$Q" PYTHONDONTWRITEBYTECODE=1; P="${PY:-python3}"
"$P" "$Q/estrai.py" "$Q/../../../web" capp.npz; "$P" "$Q/stoffa.py"; "$P" "$Q/foglio.py"; "$P" "$Q/esporta.py"
