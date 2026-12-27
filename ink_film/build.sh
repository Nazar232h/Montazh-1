#!/bin/sh
# собрать фильм заново: нужны node+playwright, python3+numpy+scipy, ffmpeg
set -e; cd "$(dirname "$0")"; F=${1:-frames}
python3 sound.py & node render.js "$F" all; wait
ffmpeg -v error -y -framerate 12 -i "$F/%04d.jpg" -i sound.wav -r 24 -c:v libx264 -preset medium -crf 23 -maxrate 9M -bufsize 18M -pix_fmt yuv420p -c:a aac -b:a 256k -t 40 -movflags +faststart ink_film_40s.mp4
