#!/bin/sh
# собрать заново: нужны node+playwright и ffmpeg. Звук - audio.m4a
set -e; cd "$(dirname "$0")"; F=${1:-frames}
node render.js "$F" all
ffmpeg -v error -y -framerate 24 -i "$F/%04d.jpg" -i audio.m4a -c:v libx264 -preset medium -crf 20 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -c:a aac -ar 44100 -b:a 192k -t 19 -movflags +faststart love_edit.mp4
