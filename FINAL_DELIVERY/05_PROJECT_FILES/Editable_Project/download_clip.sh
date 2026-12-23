#!/bin/bash
id=$1; f=clips/$id.mp4; [ -s $f ] && exit
code=$(curl -sL --max-time 170 --retry 2 -o $f.part -w '%{http_code} %{url_effective}' "https://www.pexels.com/download/video/$id/")
case $code in 20*) mv $f.part $f; echo "$id $code" >> dl.log;; *) rm -f $f.part; echo "$id FAIL $code" >> dl.log;; esac
