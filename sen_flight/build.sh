#!/bin/sh
# ./build.sh исходный_эдит.mp4 — звук берётся из него; нужны ffmpeg, python3 + numpy opencv-python-headless pillow
# (sprites/ уже готовы: matte.py вырезает персонажей, prep.py делает ч/б и огненный варианты)
set -e; IN=$(realpath "$1"); cd "$(dirname "$0")"; T=${2:-$(mktemp -d)}; PY=${PY:-python3}
for i in 0 1 2 3; do $PY flight.py "$T" $i/4 & done; wait
ffmpeg -v error -y -framerate 30 -i "$T/%04d.png" -i "$IN" -map 0:v -map 1:a:0 -t 29.4 -af "afade=t=out:st=27.6:d=1.7" \
 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -colorspace bt709 -color_primaries bt709 -color_trc bt709 \
 -c:v libx264 -preset medium -crf 18 -maxrate 10M -bufsize 20M -c:a aac -b:a 256k -movflags +faststart sen_flight.mp4
