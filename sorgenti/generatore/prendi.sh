#!/bin/bash
# copia le immagini generate (Codex) scelte nel progetto, in JPEG di qualita'
mkdir -p immagini; for f in "$1"/*.png; do n=$(basename "$f" .png); [ -f immagini/$n.jpg ] || magick "$f" -quality 94 immagini/$n.jpg; done; ls immagini | wc -l
