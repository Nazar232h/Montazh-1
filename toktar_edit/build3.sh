#!/bin/sh
# usage: build3.sh WORKDIR — same sources as build2.sh
set -e; W=$1; export OMP_NUM_THREADS=1
[ -n "$ENCODE_ONLY" ] || seq 0 23 | xargs -P4 -I{} python3 render3.py $W {} 24
python3 sfx3.py $W $W/mix3.wav
ffmpeg -v error -y -framerate 60 -i $W/out3/%05d.jpg -i $W/mix3.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
 -c:v libx264 -preset medium -crf 18 -maxrate 22M -bufsize 30M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 21.8 -movflags +faststart toktar_edit_v3_4x3.mp4
