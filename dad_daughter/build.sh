#!/bin/sh
# ./build.sh исходник.mp4 результат.mp4   (node+playwright, python3+opencv+numpy, ffmpeg)
set -e; T=$(mktemp -d); mkdir "$T/f"; D=$(dirname "$0")
ffmpeg -v error -i "$1" "$T/f/%04d.png" & NODE_PATH=$(npm root -g) node "$D/girl.js" "$T/g"; wait
python3 "$D/film.py" "$T/f" "$T/g" "$T/o"
ffmpeg -v error -y -framerate 24 -i "$T/o/%04d.png" -i "$1" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 16 -pix_fmt yuv420p -c:a copy -movflags +faststart "$2"
rm -rf "$T"
