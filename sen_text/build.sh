#!/bin/sh
# ./build.sh исходный_эдит.mp4 папка_масок [врем_папка] — маски персонажей заранее: masks.py 0..3 эдит isnet.onnx (пишет в ./mk); кадры и звук остаются исходными, сверху ложится текст; нужны ffmpeg, python3 + numpy opencv-python-headless pillow
set -e; IN=$(realpath "$1"); MK=$(realpath "$2"); cd "$(dirname "$0")"; T=${3:-$(mktemp -d)}; mkdir -p "$T"; PY=${PY:-python3}
for i in 0 1 2 3; do $PY overlay.py "$IN" "$MK" "$T/$i.mp4" $i/4 & done; wait
for i in 0 1 2 3; do echo "file '$T/$i.mp4'"; done > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -i "$IN" -map 0:v -map 1:a:0 -c copy -movflags +faststart sen_text.mp4
