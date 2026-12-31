# python frames.py out.png t1 t2 ... -> contact sheet from the finished shots (plus captions if cap.ass is given by FINAL=final.mp4)
import sys,json,subprocess,os; A=sys.argv; sys.argv=A[:1]
from shot import name,P
o=A[1]; ims=[]
for k,(j,s) in enumerate([(j,s) for j,s in enumerate(P['shots']) if os.path.exists(name(j,s))][int(A[2])::int(A[3])][:40]):
    f=f'prev/_f{k:02d}.png'; subprocess.run(['ffmpeg','-v','error','-y','-ss',f"{s['dur']*.6:.2f}",'-i',name(j,s),'-frames:v','1','-vf',f"scale=480:-1,drawtext=text='{s['seg'] if 'seg' in s else j} {j}':fontsize=26:fontcolor=yellow:box=1:boxcolor=black",f]); ims.append(f)
subprocess.run(['ffmpeg','-v','error','-y','-start_number','0','-i','prev/_f%02d.png','-vf',f'tile=5x{-(-len(ims)//5)}','-frames:v','1',o])
for f in ims: os.remove(f)
