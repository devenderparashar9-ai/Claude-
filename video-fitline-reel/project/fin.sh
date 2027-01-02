set -e
seq 0 11 | xargs -P 4 -I{} python3 comp.py {}
for i in $(seq -w 0 11); do echo "file 'out/$i.mp4'"; done > l.txt
ffmpeg -v error -y -f concat -safe 0 -i l.txt -i audio.m4a -map 0:v -map 1:a -c copy -movflags +faststart final.mp4
ffprobe -v error -show_entries stream=codec_name,width,height,nb_frames,duration:format=size,bit_rate -of compact final.mp4
