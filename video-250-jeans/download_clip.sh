#!/bin/bash
# bash download_clip.sh <pexels id>  -> clips/<id>.mp4 (original quality)
id=$1; f=clips/$id.mp4; [ -s $f ] && exit
code=$(curl -sL --max-time 170 --retry 2 -o $f.part -w '%{http_code}' "https://www.pexels.com/download/video/$id/")
case $code in 20*) mv $f.part $f;; *) rm -f $f.part; echo "$id FAIL $code";; esac
