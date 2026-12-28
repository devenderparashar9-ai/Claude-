python3 audio.py
G=$(ffmpeg -hide_banner -i mix.wav -af ebur128 -f null - 2>&1 | grep " I:" | tail -1 | awk '{print -14-$2}')
ffmpeg -v error -y -i mix.wav -af "volume=${G}dB,aresample=192000,alimiter=limit=0.80:attack=3:release=60:level=0,aresample=48000" final.wav; echo gain $G
