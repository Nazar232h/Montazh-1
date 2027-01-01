#!/bin/sh
# build.sh <src: f/ интро, h/ вырезанная голова, t/ кадры TikTok; всё 30 к/с> <интро.mov> <tiktok.mp4> [кадры]
set -e; cd "$(dirname "$0")"; F=${4:-frames}
python3 sound43.py "$2" "$3" sound.wav & node render.js "$F" "$1" all; wait
ffmpeg -v error -y -framerate 30 -i "$F/%04d.jpg" -i sound.wav -c:v libx264 -preset medium -crf 18 -maxrate 14M -bufsize 28M -pix_fmt yuv420p -vf "scale=out_range=tv:out_color_matrix=bt709" -color_range tv -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a aac -b:a 256k -shortest -movflags +faststart ansagan_43.mp4
