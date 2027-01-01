#!/bin/sh
# build.sh <src: f/ кадры 1080x1920 30 к/с, h/ вырезанная голова> <твоё видео> <второй ролик>
set -e; cd "$(dirname "$0")"; F=${4:-frames}
python3 sound.py "$2" "$3" sound.wav; node render.js "$F" "$1" all
ffmpeg -v error -y -framerate 30 -i "$F/%04d.jpg" -i sound.wav -c:v libx264 -preset medium -crf 22 -maxrate 10M -bufsize 20M -pix_fmt yuv420p -color_range tv -vf "scale=out_range=tv:out_color_matrix=bt709" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart dream_reel.mp4
