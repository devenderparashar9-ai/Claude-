# swap the interpolated in-between frames of the throw with real renders (b3/out/khuli_N.jpg, N = scene frame)
import subprocess,os,shutil,glob
os.chdir('/root/w'); shutil.rmtree('kf',ignore_errors=True); os.makedirs('kf')
subprocess.run('ffmpeg -v error -y -framerate 12.5 -i b3/out/khuli/%04d.jpg -vf minterpolate=fps=25:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1:scd=none -qscale:v 1 -start_number 0 kf/%04d.jpg',shell=True,check=True)
for i,f in enumerate(sorted(glob.glob('b3/out/khuli/*.jpg'))):
    if os.path.exists(f'kf/{2*i:04d}.jpg'): shutil.copy(f,f'kf/{2*i:04d}.jpg')
for N in range(40,91,2): shutil.copy(f'b3/out/khuli_{N}.jpg',f'kf/{N-1:04d}.jpg')
for o,x in(('khuli',''),('khuli_r',',reverse')):
    subprocess.run(f'ffmpeg -v error -y -framerate 25 -i kf/%04d.jpg -vf scale=in_range=pc:out_range=tv:in_color_matrix=bt601:out_color_matrix=bt709{x},format=yuv420p -c:v libx264 -preset fast -crf 10 -colorspace bt709 -color_primaries bt709 -color_trc bt709 -color_range tv clips/{o}.mp4',shell=True,check=True)
