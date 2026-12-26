#!/bin/zsh
# vedi.sh prefisso : sequenza ravvicinata, tabella delle velocita' e foglio
cd ${0:A:h}; P=$1; (echo "window.SEQN='$P';window.SEQO={${2}};"; cat seq.js) > ../prove12/_$P.js; perl -e 'alarm 110; exec @ARGV' node registra.mjs ../prove12/_$P.js 640 640 | grep -v -e tetti -e 404; node veloc.mjs ../prove12/$P.js 3; cd ../prove12; ffmpeg -v error -y -pattern_type glob -i "${P}0*.jpg" -vf 'scale=360:-1,tile=6x4' -frames:v 1 ${P}_f.jpg
