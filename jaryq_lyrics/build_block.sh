#!/bin/bash
# build_block.sh song.mp4 clip.mp4 [out.mp4]
# Static lyric block over a darkened clip. The clip's sound is dropped, its first 5.33 s are
# skipped to match the song length, and the crop (still 4:3) leaves out the captions at the bottom.
set -euo pipefail
cd "$(dirname "$0")"
song=$(realpath "$1"); clip=$(realpath "$2"); out=${3:-jaryq_block_4x3.mp4}
w=$(mktemp -d); trap 'rm -rf "$w"' EXIT
python3 block.py "$w/t.png"
ffmpeg -v error -y -ss 5.333 -i "$clip" -i "$song" -i "$w/t.png" -filter_complex \
 "[0:v]fps=30,crop=704:528:32:0,scale=1440:1080:flags=lanczos,unsharp=5:5:0.3,format=gbrp,colorchannelmixer=rr=0.48:gg=0.48:bb=0.48,tpad=stop_mode=clone:stop_duration=1[bg];[bg][2:v]overlay=format=gbrp,format=yuv420p[v]" \
 -map "[v]" -map 1:a -c:v libx264 -preset medium -crf 18 -c:a copy -t 32.67 -movflags +faststart "$out"
