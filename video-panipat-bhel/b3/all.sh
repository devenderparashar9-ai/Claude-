# full 3D render, resumable queue; frames -> ../clips/NAME.mp4
cd /root/w/b3; export PC=100; P="nice -n 10 ../b/bin/python"
enc(){ n=$1; o=$2; x=$3; nice ffmpeg -v error -y -framerate 12.5 -i out/$n/%04d.jpg -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none$x,format=yuv420p" -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv ../clips/$o.mp4 && echo CLIP $o; }
$P hero.py; enc hero hero
$P khuli.py; enc khuli khuli; enc khuli khuli_r ,reverse
$P taar.py tight; enc taar_tight taar_tight; $P taar.py loose; enc taar_loose taar_loose
$P grade.py; enc grade grade
$P press.py loose; enc press_loose press_loose; $P press.py tight; enc press_tight press_tight
for k in hole stain size tag; do $P macro.py $k; enc mac_$k mac_$k; done
$P godown.py; enc godown godown
echo RENDERED
