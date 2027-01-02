#!/bin/bash
# needs the prep.sh outputs, work/eyes.mp4 and work/song.wav (the recording the clip was sung to)
set -e; cd "$(dirname "$0")"; N=$(python3 song.py --total); rm -f work/sl.txt; P=()
for i in 0 1 2 3; do python3 song.py work/q$i.mp4 $((N*i/4)) $((N*(i+1)/4)) & P+=($!); echo "file q$i.mp4" >> work/sl.txt; done
for p in "${P[@]}"; do wait $p; done
ffmpeg -v error -y -f concat -i work/sl.txt -i work/song.wav -map 0:v -map 1:a -af "afade=t=in:d=0.02,afade=t=out:st=29.6:d=1.35,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -t 30.99 -c:v libx264 -crf 21 -preset medium -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 192k -movflags +faststart reel_song_v2.mp4
