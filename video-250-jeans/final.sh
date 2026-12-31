O=${1:-final.mp4}
T=$(python3 -c "import json;print(json.load(open('plan.json'))['total'])")
ffmpeg -hide_banner -v error -stats -y -f concat -safe 0 -i list.txt -i audio/mix.wav -filter_complex "[0:v]ass=cap.ass,fade=t=in:d=0.4,fade=t=out:st=$(echo "$T-0.7"|bc):d=0.7,format=yuv420p[v]" -map "[v]" -map 1:a -c:v libx265 -preset fast -crf 19.5 -tag:v hvc1 -x265-params log-level=error:keyint=50:colorprim=bt709:transfer=bt709:colormatrix=bt709 -r 25 -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -c:a aac -b:a 256k -ar 48000 -t $T -movflags +faststart $O
