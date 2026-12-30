#!/bin/sh
# ./build.sh исходный_клип.mp4 — из него берётся звук (10.5–35.1 с); нужны ffmpeg, python3 + numpy opencv-python-headless pillow
# sprites/ и video/ уже готовы (matte.py, prep.py — как сделаны; align.py — тайминги слов)
set -e; IN=$(realpath "$1"); cd "$(dirname "$0")"; T=${2:-$(mktemp -d)}; PY=${PY:-python3}
for i in 0 1 2 3; do $PY film.py "$T" $i/4 & done; wait
ffmpeg -v error -y -framerate 30 -i "$T/%04d.png" -ss 10.5 -i "$IN" -map 0:v -map 1:a:0 -t 24.6 -af "afade=t=in:d=0.4,afade=t=out:st=22.9:d=1.7" \
 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -c:v libx264 -preset medium -crf 18 -maxrate 9M -bufsize 18M -c:a aac -b:a 256k -movflags +faststart qoshtasqym.mp4
