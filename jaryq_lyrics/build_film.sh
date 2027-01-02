#!/bin/bash
# build_film.sh song.mp4 film.mp4 [out.mp4]
# Lyrics over the black-and-white film clip: its sound is dropped, 16:9 is cropped to 4:3
# (which also removes the corner logo), and long shots lose their tails to fit the song.
set -euo pipefail
cd "$(dirname "$0")"
song=$(realpath "$1"); film=$(realpath "$2"); out=${3:-jaryq_film_4x3.mp4}
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
fc=$(python3 text.py "$w" shadow)
in=(); for f in "$w"/l?.png; do in+=(-loop 1 -framerate 30 -t 33 -i "$f"); done
keep=""
for r in 0:18.93 19.633:23.23 24.133:27.93 28.533:29.93 30.933:34.1 36.1:38; do
  keep+="${keep:+ + }gte(t,${r%:*}-0.016)*lt(t,${r#*:}-0.016)"
done
x="if(between(t,19.617,21.084),220,if(between(t,21.084,24.117),130,if(between(t,24.117,25.784),20,160)))"
ffmpeg -v error -y -i "$film" -i "$song" "${in[@]}" -filter_complex \
 "[0:v]fps=30,crop=960:720:x='$x':y=0,select='$keep',setpts=N/30/TB,scale=1440:1080:flags=lanczos,unsharp=5:5:0.3,tpad=stop_mode=clone:stop_duration=1[bg];$fc;[v5]fade=out:st=32.07:d=0.6,format=yuv420p[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -c:a copy -t 32.67 -movflags +faststart "$out"
