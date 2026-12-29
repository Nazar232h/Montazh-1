#!/bin/sh
# Пересборка: node + playwright, python3 (librosa, fonttools, brotli), ffmpeg.
# Рядом нужен song.mp3 — трек beckth «Жаңа Өмір» (25 с), в репозиторий отдельно не положен.
set -e; cd "$(dirname "$0")"; mkdir -p out
npm i --no-save three@0.188.0 opentype.js esbuild @fontsource/fira-sans-extra-condensed @fontsource/unbounded
ffmpeg -v error -y -i song.mp3 -ar 44100 a.wav; python3 prep.py
npx esbuild film.js --bundle --outfile=bundle.js
for i in 0 1 2 3; do node render.js fr 1 4 60 $i/4 & done; wait
ffmpeg -v error -y -framerate 60 -i fr/%05d.jpg -i song.mp3 -vf "scale=out_color_matrix=bt709:out_range=tv,format=yuv420p" -c:v libx264 -crf 20 -maxrate 14M -bufsize 28M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -af "afade=t=out:st=24.6:d=0.4" -c:a aac -b:a 192k -t 25 -movflags +faststart jana_omir_edit.mp4
