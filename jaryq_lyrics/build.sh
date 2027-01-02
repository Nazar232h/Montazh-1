#!/bin/bash
# build.sh song.mp4 background.mp4 [out.mp4]
# Lyric video, 4:3: song audio only, background's own sound and captions removed.
set -euo pipefail
cd "$(dirname "$0")"
song=$(realpath "$1"); bg=$(realpath "$2"); out=${3:-jaryq_4x3.mp4}
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
python3 clean.py "$bg" "$w/clean.mkv"
# Slow the 15.3 s clip to song length with motion interpolation, in parallel chunks.
K=2.14
for i in 0 1 2 3; do
  f0=$((i*115)); f1=$((f0+117))
  ffmpeg -v error -y -i "$w/clean.mkv" -vf "trim=start_frame=$f0:end_frame=$f1,setpts=(PTS-STARTPTS)*$K,minterpolate=fps=30:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:scd=none,trim=duration=$(python3 -c "print(115*$K/30)")" \
    -c:v libx264 -preset veryfast -crf 10 "$w/s$i.mkv" & p[$i]=$!
done
for x in "${p[@]}"; do wait "$x"; done
for i in 0 1 2 3; do echo "file '$w/s$i.mkv'"; done > "$w/list"
fc=$(python3 text.py "$w")
in=(); for f in "$w"/l?.png; do in+=(-loop 1 -framerate 30 -t 33 -i "$f"); done
ffmpeg -v error -y -f concat -safe 0 -i "$w/list" -i "$song" "${in[@]}" -filter_complex \
 "[0:v]fps=30,scale=1440:1080:flags=lanczos,unsharp=5:5:0.4,tpad=stop_mode=clone:stop_duration=2[bg];$fc;[v5]fade=in:d=0.4,fade=out:st=32.07:d=0.6,format=yuv420p[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -c:a copy -t 32.67 -movflags +faststart "$out"
