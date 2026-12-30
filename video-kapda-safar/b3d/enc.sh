# frames -> clips/b_NAME.mp4 (scenes rendered at 12.5 fps get motion-interpolated to 25)
cd "$(dirname "$0")"; mkdir -p ../clips
for n in ${@:-ward drop mount globe1 globe2 shred woman blanket}; do
  [ -f out/$n/0000.jpg ] || { echo skip $n; continue; }
  case $n in drop|shred) r=25; vf="format=yuv420p";; *) r=12.5; vf="minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none,format=yuv420p";; esac
  nice ffmpeg -v error -y -framerate $r -i out/$n/%04d.jpg -vf "scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709,$vf" -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv ../clips/b_$n.mp4 && echo $n $(ffprobe -v error -show_entries format=duration -of csv=p=0 ../clips/b_$n.mp4)
done
