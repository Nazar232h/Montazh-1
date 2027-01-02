#!/bin/bash
# bash build.sh WORKDIR  -> kik_klep_4x3.mp4 (renders on 4 cores)
set -e; X=$1; N=603
for k in 0 1 2 3; do python film.py video $((N*k/4)) $((N*(k+1)/4)) $X/work/v$k.mp4 & done; wait
printf "file v%s.mp4\n" 0 1 2 3 > $X/work/vl.txt
ffmpeg -v error -y -f concat -i $X/work/vl.txt -i $X/work/mix.wav -map 0:v -map 1:a -c:v libx264 -crf 21 -preset fast -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart kik_klep_4x3.mp4
