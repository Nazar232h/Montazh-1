#!/bin/bash
# src/: ski/%04d.jpg, cof/%04d.jpg, cut/*.png (вырезки), snd.mp4 (видео со звуком)
set -e; cd "$(dirname "$0")"; mkdir -p parts; : > parts/l.txt; N=3060; K=4; pids=()
for k in $(seq 0 $((K-1))); do python3 film.py chunk $((N*k/K)) $((N*(k+1)/K)) parts/$k.mp4 & pids+=($!); echo "file $k.mp4" >> parts/l.txt; done
for p in "${pids[@]}"; do wait $p; done
for k in $(seq 0 $((K-1))); do ffmpeg -v error -y -i parts/$k.mp4 -c:v libx264 -preset fast -crf 24 -maxrate 14M -bufsize 20M -threads 1 parts/s$k.mp4 & done; wait
sed 's/file /file s/' parts/l.txt > parts/s.txt
ffmpeg -v error -y -f concat -i parts/s.txt -i src/snd.mp4 -map 0:v -map 1:a -c copy -movflags +faststart coffee_motion_4x3.mp4
