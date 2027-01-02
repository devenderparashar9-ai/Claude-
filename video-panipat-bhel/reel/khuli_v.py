# opening shot, vertical: EV=2 frames interpolated, the fast throw (scene frames 40-90) uses real frames -> c3/khuli.mp4, khuli_r.mp4
import subprocess,os,shutil,glob
O='../b3/out/'; shutil.rmtree('kf',ignore_errors=True); os.makedirs('kf')
subprocess.run(f'ffmpeg -v error -y -framerate 12.5 -i {O}v_khuli/%04d.jpg -vf minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none -qscale:v 1 -start_number 0 kf/%04d.jpg',shell=True,check=True)
for i,f in enumerate(sorted(glob.glob(O+'v_khuli/*.jpg'))):
    if os.path.exists(f'kf/{2*i:04d}.jpg'): shutil.copy(f,f'kf/{2*i:04d}.jpg')
for N in range(40,91,2): shutil.copy(f'{O}v_khuli_{N}.jpg',f'kf/{N-1:04d}.jpg')
for o,x in(('khuli',''),('khuli_r',',reverse')):
    subprocess.run(f'ffmpeg -v error -y -framerate 25 -i kf/%04d.jpg -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709{x},format=yuv420p -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv c3/{o}.mp4',shell=True,check=True)
