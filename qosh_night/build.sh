#!/bin/sh
# ./build.sh клип.mp4 [врем_папка] — нужны ffmpeg, python3 + numpy scipy opencv-python-headless pillow
set -e; IN=$(realpath "$1"); cd "$(dirname "$0")"; T=${2:-$(mktemp -d)}; mkdir -p "$T"; PY=${PY:-python3}
for i in 0 1 2 3; do $PY film.py "$IN" "$T/$i.mp4" $i/4 & done; $PY mix.py "$IN" "$T/mix.wav"; wait
for i in 0 1 2 3; do echo "file '$T/$i.mp4'"; done > "$T/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$T/l.txt" -i "$T/mix.wav" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 20 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart qosh_night.mp4
