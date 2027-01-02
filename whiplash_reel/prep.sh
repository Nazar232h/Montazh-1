#!/bin/bash
# one-time analysis: person matte, face landmarks, graded copy. Run with SRC=<clip>; needs models/rvm.onnx and models/face.task
set -e; cd "$(dirname "$0")"; mkdir -p work; cp "${SRC:?}" src.mp4
python3 prep_matte.py; python3 prep_face.py; python3 prep_mkcube.py
ffmpeg -v error -y -i src.mp4 -an -vf "hqdn3d=2:1.5:5:5,format=gbrp10le,gradfun=1.2:16,lut3d=w.cube:interp=tetrahedral,format=yuv420p" -c:v libx264 -crf 9 -preset veryfast -fps_mode passthrough work/graded.mp4
ffmpeg -v error -y -i src.mp4 -an -vf "hqdn3d=1.5:1:4:4,gradfun=1.0:16,format=yuv420p" -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:v libx264 -crf 9 -preset veryfast -fps_mode passthrough work/plain.mp4
