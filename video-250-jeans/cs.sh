#!/bin/bash
# contact strip: 3 frames per clip -> prev/<id>.jpg
f=$1; i=$(basename $f .mp4); o=prev/$i.jpg; [ -s $o ] && exit; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 $f)
for k in 1 2 3; do t=$(printf '%.2f' $(echo "$d*(2*$k-1)/6"|bc -l)); ffmpeg -v error -y -ss $t -threads 1 -i $f -frames:v 1 -vf "scale=300:169:force_original_aspect_ratio=decrease,pad=300:169:(ow-iw)/2:(oh-ih)/2" prev/_$i.$k.png; done
ffmpeg -v error -y -i prev/_$i.1.png -i prev/_$i.2.png -i prev/_$i.3.png -filter_complex "hstack=3" $o; rm -f prev/_$i.*
