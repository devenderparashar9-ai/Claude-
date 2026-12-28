#!/bin/bash
# 3D version:  bash build3d.sh   (pehle voice aur assemble.py). NODE_PATH mein three, esbuild, playwright, @napi-rs/canvas
set -e; cd "$(dirname "$0")"; mkdir -p out; D=${DIR:-.}; NAME=${NAME:-char-lifafe-3d-1080p}; PY=${PY:-python3}
F=$($PY -c "import json,math;print(math.ceil(json.load(open('$D/timeline.json'))['dur']*30))"); P=4; rm -f out/p*.mp4*
for i in 0 1 2 3; do node render3d.js $((F*i/P)) $((F*(i+1)/P)) out/p$i.mp4 & done; wait
for i in 0 1 2 3; do echo "file p$i.mp4"; done > out/list.txt
(cd $D; $PY sound.py "$OLDPWD"/out/p*.mp4.json)
ffmpeg -v error -y -f concat -safe 0 -i out/list.txt -i $D/audio/mix.wav -map 0:v -map 1:a -c:v copy -af "highpass=f=55,acompressor=threshold=0.16:ratio=2.2:attack=8:release=140,loudnorm=I=-14:TP=-1.5:LRA=11" -ar 48000 -c:a aac -b:a 256k -shortest -movflags +faststart out/$NAME.mp4
echo BUILT
