#!/bin/zsh
# gira_tutto.sh [cartella_quadri] [cartella_4k] : le sei riprese a 1920x1080, disegnate a scala 2 (3840x2160) e ridotte con lanczos; una pagina per volta. Esce JPEG 4:4:4 alla qualita' massima. Non cancella niente: i quadri 4K restano nella seconda cartella (circa 6 GB)
D=${0:A:h}; cd $D; Q=${1:-$D/../prove12/q}; T=${2:-$D/../prove12/q4k}; mkdir -p $Q $T
for g in ${=GRUPPI:-torre5 bra6 corda7 vic6 corsa8 fin8}; do
 node gira.mjs --esce $T --w 1920 --h 1080 --scala 2 --q 100 --solo $g | grep -v Failed
 ffmpeg -v error -y -start_number 0 -i $T/${g}_%04d.jpg -vf "scale=1920:1080:flags=lanczos+accurate_rnd+full_chroma_int+full_chroma_inp,format=yuvj444p" -qmin 1 -q:v 1 -start_number 0 $Q/${g}_%04d.jpg && cp $T/$g.json $Q/
 echo $g $(ls $Q | grep -c "^${g}_") quadri, in tutto $(du -sh $Q | cut -f1) e 4K $(du -sh $T | cut -f1); done
