#!/bin/bash
# impacchetta il visualizzatore; NM = cartella node_modules con three, n8ao, postprocessing, three-mesh-bvh, esbuild
set -e
cd "$(dirname "$0")/web"; node ../generatore/scena.mjs
# I bassorilievi si rigenerano soltanto se cambiano i profili o le mappe.
portali=../generatore/cache/portali.glb
for fonte in ../generatore/blender/{base,portali}.py ../generatore/immagini/{fregi,girali}.png; do
  if [ ! -f "$portali" ] || [ "$fonte" -nt "$portali" ]; then
    B=/Applications/Blender.app/Contents/MacOS/Blender
    [ -x "$B" ] || B=blender
    "${BLENDER:-$B}" -b --python-exit-code 1 -P ../generatore/blender/portali.py
    break
  fi
done
if [ "$portali" -nt data/portali.glb ] || [ ../generatore/portali.mjs -nt data/portali.glb ]; then
  node ../generatore/portali.mjs
fi
[ -f data/consegne.json ] || echo "{}" > data/consegne.json   # la prima volta la griglia non c'e' ancora
node ../generatore/scena_gioco.mjs      # scene scritte in scene/*.scena: tour e consegne
NODE_PATH="$NM" "$NM/.bin/esbuild" src/operaio.js --bundle --format=esm --minify --outfile=operaio.js --log-level=warning      # il lavoratore che apre le celle
NODE_PATH="${NM:?}" "$NM/.bin/esbuild" src/main.js --bundle --format=esm --minify --outfile=app.js --log-level=warning
[ ! -f src/lab.js ] || NODE_PATH="$NM" "$NM/.bin/esbuild" src/lab.js --bundle --format=esm --minify --outfile=lab.js --log-level=warning      # animazioni.html: laboratorio, pista di prova e vettori; solo per chi sviluppa, non si pubblica
# lo stile: variabili comuni alle due pagine e interfaccia della visita (le regole annidate si sciolgono per i browser meno recenti)
"$NM/.bin/esbuild" src/variabili.css src/interfaccia.css --minify --target=chrome105,safari15.4,firefox121 --outdir=. --log-level=warning; Vs=$(cat variabili.css interfaccia.css | shasum | cut -c1-8); sed -i '' -E "s/((variabili|interfaccia)\.css)(\?v=[a-z0-9]*)?\"/\1?v=$Vs\"/g" scena.html index.html
# colori e maschere in WebP (la meta' dei byte); si rifanno solo se il JPEG e' piu' recente
if command -v cwebp >/dev/null; then for f in tex/*_diff.jpg tex/*_arm.jpg; do w="${f%.jpg}.webp"; if [ "$f" -nt "$w" ]; then cwebp -quiet -mt -sharp_yuv -q $([[ $f == *_arm* ]] && echo 90 || echo 86) "$f" -o "$w"; fi; done; fi
# superfici a meta' lato per i computer con meno memoria (qualita.js)
mkdir -p tex/m; "${PY:-python3}" ../generatore/mezze.py
# la citta' a celle di mappa, solo se i modelli sono cambiati; i modelli interi non si pubblicano piu' e stanno nella cache (chi li scrive ancora in web/data li trova spostati qui)
T="${SAVONA_TMP:-$PWD/../generatore/cache}"; mkdir -p "$T/lod"; for f in savona citta tetti; do if [ -f data/$f.glb ]; then mv data/$f.glb "$T/lod/$f.glb"; cp "$T/lod_$f.json" "$T/lod/lod_$f.json"; fi; done; rm -f data/lod.json
node ../generatore/celle.mjs "$NM" "$T/lod" data
# l'impronta di ogni file nella pagina, e le copie compresse dei binari
node ../generatore/impronte.mjs . "$T" scena.html
"${PY:-python3}" ../generatore/pagine.py scena.html gioco.html      # il gioco ha la sua pagina
# la presentazione (index.html) e' ferma e leggera: si versionano solo filmato, sottotitoli e immagini
if [ -d film ]; then W=$(stat -f '%N %z %m' film/* | shasum | cut -c1-8); sed -i '' -E "s#(film/[A-Za-z0-9_-]+\.[a-z0-9]+)(\?v=[a-z0-9]*)?#\1?v=$W#g" index.html; fi
