#!/bin/sh
# собрать ролик заново: нужны node+playwright и ffmpeg
set -e; cd "$(dirname "$0")"; F=${1:-frames}
node render.js "$F" all
ffmpeg -v error -y -framerate 15 -i "$F/%04d.jpg" -i audio.m4a -r 30 -c:v libx264 -preset medium -crf 21 -pix_fmt yuv420p -c:a aac -b:a 192k -t 90 -movflags +faststart coffee_talk.mp4
