#!/bin/sh
# usage: build.sh WORKDIR  — WORKDIR/dl holds ig1..ig4.mp4 (reels) and tt3.mp4 (song), WORKDIR/models the YOLO weights
set -e; W=$1; export OMP_NUM_THREADS=1
[ -d $W/fr ] || { python3 prep.py $W; seq 0 3 | xargs -P4 -I{} python3 prep.py $W {} 4; }
[ -n "$ENCODE_ONLY" ] || seq 0 11 | xargs -P4 -I{} python3 render.py $W {} 12
ffmpeg -v error -y -framerate 60 -i $W/out/%05d.jpg -i $W/dl/tt3.mp4 -map 0:v -map 1:a -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" \
 -c:v libx264 -preset medium -crf 17 -maxrate 24M -bufsize 32M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -t 14.35 -movflags +faststart toktar_edit_4x3.mp4
