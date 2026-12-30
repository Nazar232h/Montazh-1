#!/bin/sh
# ./build.sh клип1.mp4 клип2.mp4 папка_с_фото(ph0.jpg…ph9.jpg) modnet.onnx [врем_папка] — нужны ffmpeg, python3 + numpy scipy opencv-python-headless pillow onnxruntime
set -e; A=$(realpath "$1"); V=$(realpath "$2"); D=$(realpath "$3"); M=$(realpath "$4"); cd "$(dirname "$0")"; T=${5:-$(mktemp -d)}; PY=${PY:-python3}; mkdir -p "$T" "$D/c" "$D/k"
[ -f "$D/c/1010.jpg" ] || { for i in 0 1 2 3; do $PY prep.py "$V" "$D/c" "$D/k" "$M" $i/4 & done; wait; }
for i in 0 1 2 3; do $PY film.py "$A" "$D" "$T/$i.mp4" $i/4 & done; $PY mix.py "$A" "$T/mix.wav"; wait
for i in 0 1 2 3; do echo "file '$T/$i.mp4'"; done > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -i "$T/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 19 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart toqtatpasan.mp4
