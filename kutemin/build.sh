#!/bin/bash
# ./build.sh <исходный клип с песней> <временная папка>
set -e; cd "$(dirname "$0")"; python3 sound.py "$1" "$2/track.wav"; node render.js "$2/frames" all
ffmpeg -v error -y -framerate 30 -i "$2/frames/%04d.jpg" -i "$2/track.wav" -c:v libx264 -preset medium -crf 17 -pix_fmt yuv420p -c:a aac -b:a 192k -shortest -movflags +faststart kutemin_reels.mp4
