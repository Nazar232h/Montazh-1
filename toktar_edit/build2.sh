#!/bin/sh
# usage: build2.sh WORKDIR — like build.sh; WORKDIR/dl also holds n1..n6.mp4 (second batch of reels)
set -e; W=$1; export OMP_NUM_THREADS=1
[ -n "$ENCODE_ONLY" ] || { python3 prep.py $W; seq 0 3 | xargs -P4 -I{} python3 prep.py $W {} 4; seq 0 15 | xargs -P4 -I{} python3 render2.py $W {} 16; }
python3 sfx.py $W $W/mix2.wav
ffmpeg -v error -y -framerate 60 -i $W/out2/%05d.jpg -i $W/mix2.wav -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
 -c:v libx264 -preset medium -crf 18 -maxrate 24M -bufsize 32M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 14.35 -movflags +faststart toktar_edit_v2_4x3.mp4
