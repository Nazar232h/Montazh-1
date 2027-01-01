#!/bin/sh
# Карточка на белом фоне 9:16. Использование: white_916.sh вход.mp4 выход.mp4
# Ширина 76% кадра, наклон 0.6 градуса влево, центр чуть выше середины; в конце карточка тает в белый.
ffmpeg -v error -y -i "$1" -filter_complex "color=white:s=1080x1920:r=30,format=gbrp[bg];[0:v]scale=822:1096:flags=lanczos,format=gbrap,fade=out:st=48.6:d=0.4:alpha=1,pad=iw+60:ih+60:30:30:color=white@0,rotate=-0.6*PI/180:c=white@0:bilinear=1[v];[bg][v]overlay=x=547-w/2:y=931-h/2:shortest=1:format=gbrp,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[o]" \
 -map "[o]" -map 0:a -c:v libx264 -preset fast -crf 18 -maxrate 10M -bufsize 20M -colorspace bt709 -color_primaries bt709 -color_trc bt709 -c:a copy -movflags +faststart "$2"
