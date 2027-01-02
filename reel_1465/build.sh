#!/bin/bash
# WORK — папка с материалами (ft/ хроника, seg/ вырезанный человек, cut/ и img/ портреты, fonts/, hook/ кадры хука, au/rec.wav и verse.wav); в репозитории их нет
set -e; : "${WORK:?укажи WORK}"; export OMP_NUM_THREADS=1; cd "$(dirname "$0")"; O=$WORK/render; mkdir -p "$O"
python3 sound.py; n=0; for r in "0 319" "319 638" "638 957" "957 1275"; do python3 reel.py $r "$O/p$n.mp4" & n=$((n+1)); done; wait
for i in 0 1 2 3; do echo "file p$i.mp4"; done > "$O/l.txt"
ffmpeg -v error -y -f concat -safe 0 -i "$O/l.txt" -i "$WORK/au/final.wav" -map 0:v -map 1:a -c:v libx264 -preset fast -crf 20 -maxrate 9M -bufsize 14M \
  -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -movflags +faststart -t 42.5 reel_1465.mp4
