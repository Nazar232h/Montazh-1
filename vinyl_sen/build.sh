#!/bin/sh
# ./build.sh исходный_эдит.mp4 — нужны ffmpeg, python3 + numpy opencv-python-headless pillow
set -e; IN=$(realpath "$1"); cd "$(dirname "$0")"; T=${2:-$(mktemp -d)}; PY=${PY:-python3}
mkdir -p "$T/src"; ffmpeg -v error -y -i "$IN" -vf scale=1066:720 -q:v 2 "$T/src/%04d.jpg"
for i in 0 1 2 3; do $PY vinyl.py "$T/src" "$T/out" $i/4 & done; wait
ffmpeg -v error -y -framerate 30 -i "$T/out/%04d.jpg" -i "$IN" -map 0:v -map 1:a:0 -t 29.4 -af "afade=t=out:st=27.4:d=1.8" \
 -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -b:a 256k -movflags +faststart vinyl_sen.mp4
