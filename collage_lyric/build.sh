#!/bin/sh
# ./build.sh песня.wav  → collage_lyric_39s.mp4 (нужны ffmpeg, node+playwright, python3+scipy)
set -e; cd "$(dirname "$0")"; F=$(mktemp -d)
python3 env.py "$1"; node render.js all "$F"
ffmpeg -v error -y -framerate 30 -i "$F/%05d.jpg" -i "$1" -c:v libx264 -preset medium -crf 20 -pix_fmt yuv420p -c:a aac -b:a 192k -t 39 -movflags +faststart collage_lyric_39s.mp4
rm -r "$F"
