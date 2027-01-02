# vertical 3D clips for the reel -> ../reel/c3/NAME.mp4 (after: bash reel.sh)
cd /root/w/b3; export VERT=1; P="nice ../b/bin/python"; mkdir -p ../reel/c3
enc(){ nice ffmpeg -v error -y -framerate $2 -i out/v_$1/%04d.jpg -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,format=yuv420p" -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv ../reel/c3/$1.mp4 && echo CLIP $1; }

EV=3 FA=10 FB=103 $P press.py loose; enc press_loose 8.3333
EV=3 FA=10 FB=94 $P press.py tight; enc press_tight 8.3333
EV=2 FB=112 $P khuli.py; $P khuli.py -- $(seq 40 2 90); echo CLIP khuli-frames
EV=3 FB=110 $P taar.py tight; enc taar_tight 8.3333
EV=3 FB=103 $P taar.py loose; enc taar_loose 8.3333
EV=4 FB=133 $P hero.py; enc hero 6.25
for k in hole stain tag; do EV=4 FB=49 $P macro.py $k; enc mac_$k 6.25; done
EV=4 FB=81 $P godown.py; enc godown 6.25
echo RENDERED
