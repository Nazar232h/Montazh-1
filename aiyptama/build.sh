#!/bin/bash
# ./build.sh <клип с песней> <временная папка>   (img/ уже отрисованы: python3 sculpt.py fallA fallB hand heart ear mirror balloon)
set -e; cd "$(dirname "$0")"; mkdir -p "$2"; node render.js "$2/sub" all; python3 merge.py "$2/sub" "$2/fr"
ffmpeg -v error -y -framerate 24 -i "$2/fr/%04d.jpg" -i "$1" -map 0:v -map 1:a -c:v libx264 -preset medium -crf 25 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -af "afade=t=out:st=17.6:d=0.55" -c:a aac -b:a 192k -shortest -movflags +faststart aiyptama.mp4
