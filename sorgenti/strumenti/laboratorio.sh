#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
for file in gente.json gente.bin gente_mov.bin; do
  if [ ! -s "web/data/$file" ]; then
    echo "Manca web/data/$file. Copiare i tre file dalla stessa build di Savona." >&2
    exit 1
  fi
done
export NODE_PATH="${NM:-$PWD/node_modules}"
"${ESBUILD:-$NODE_PATH/.bin/esbuild}" web/src/lab.js --bundle --format=esm --outfile=web/lab.js
echo "http://127.0.0.1:${PORT:-18526}/animazioni.html"
exec python3 -m http.server "${PORT:-18526}" --bind 127.0.0.1 -d web
