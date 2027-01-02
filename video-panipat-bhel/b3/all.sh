# full 3D render, only the frames the edit uses; frames -> ../clips/NAME.mp4
cd /root/w/b3; export PC=100; P="nice -n 10 ../b/bin/python"
enc(){ n=$1; o=$2; r=$3; x=$4; nice ffmpeg -v error -y -framerate $r -i out/$n/%04d.jpg -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none$x,format=yuv420p" -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv ../clips/$o.mp4 && echo CLIP $o; }
EV=4 FB=133 $P hero.py; enc hero hero 6.25
EV=2 FB=130 $P khuli.py; enc khuli khuli 12.5; enc khuli khuli_r 12.5 ,reverse
EV=2 FB=110 $P taar.py tight; enc taar_tight taar_tight 12.5; EV=2 FB=112 $P taar.py loose; enc taar_loose taar_loose 12.5
EV=2 FA=13 FB=85 $P press.py loose; enc press_loose press_loose 12.5; EV=2 FA=13 FB=92 $P press.py tight; enc press_tight press_tight 12.5
EV=4 FB=170 $P grade.py; enc grade grade 6.25
EV=4 FB=133 $P godown.py; enc godown godown 6.25
for k in hole:45 stain:57 size:45 tag:77; do EV=4 FB=${k#*:} $P macro.py ${k%:*}; enc mac_${k%:*} mac_${k%:*} 6.25; done
echo RENDERED
