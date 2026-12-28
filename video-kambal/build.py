"""python build.py <seed scene1> <seed2> <seed3> <seed4>  -> out/sample.mp4   (CLIPS=folder with the Flow clips)"""
import sys,os,json,glob,subprocess,numpy as np,librosa,soundfile as sf
sh=lambda c:subprocess.run(c,shell=True,check=True)
def tight(x,r,cap=.45):
    """trim the ends and cap pauses inside the line at `cap` seconds"""
    k=int(.06*r);out=[];p=None
    for a,b in librosa.effects.split(x,top_db=36,frame_length=1024,hop_length=256):
        a=max(0,a-k);b=min(len(x),b+k)
        if p is not None:
            if a<=p:a=p
            else:g=x[p:a];h=int(cap*r)//2;out.append(g if len(g)<=2*h else np.concatenate([g[:h],g[-h:]]))
        out.append(x[a:b]);p=b
    y=np.concatenate(out);n=int(.02*r);y[:n]*=np.linspace(0,1,n);y[-n:]*=np.linspace(1,0,n);return y
os.makedirs("out",exist_ok=True)
CLIPS=os.environ["CLIPS"];SRC=["757052de","31afea45","ec8a2055","f9da68c2"];RAW=193/24
CROP={1:"crop=iw*.8844:ih*.8844:iw*.0578:ih*.0695,"}          # clip 2 arrives letterboxed
AMB=[.010,.014,.016,.010];S=[];t=0
for i,seed in enumerate(sys.argv[1:5]):
    f=f"audio/v{i+1}_{seed}.wav";x,r=librosa.load(f,sr=None);f=f"audio/use{i+1}.wav";d=len(x:=tight(x,r))/r;sf.write(f,x,r)
    lead=.35 if i else .5;tail=.35 if i<3 else 1.6
    need=round((lead+d+tail)*24)/24;L=max(need,min(RAW,need+.4)) if i<3 else max(need,RAW)
    S.append(dict(clip=SRC[i],voice=f,at=t,len=L,**{"in":0},slow=max(1,L/RAW),vo_at=t+lead,vo_end=t+lead+d,amb=AMB[i]));t+=L
for s in S:print(s["clip"],round(s["len"],2),"slow",round(s["slow"],3),"vo",round(s["vo_end"]-s["vo_at"],2))
P=dict(clips=CLIPS,dur=t,scenes=S,dings=[]);json.dump(P,open("plan.json","w"),indent=1)
for i,s in enumerate(S):
    slow=f"minterpolate=fps={24*s['slow']:.4f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts=N/24/TB," if s["slow"]>1.004 else ""
    sh(f"ffmpeg -v error -y -i {glob.glob(CLIPS+'/'+s['clip']+'*')[0]} -an -vf \"{slow}{CROP.get(i,'')}scale=1920:1080:flags=lanczos,unsharp=5:5:0.4,tpad=stop_mode=clone:stop=4,fps=24,format=yuv420p\" -frames:v {round(s['len']*24)} -c:v libx264 -preset veryfast -crf 12 out/s{i}.mp4")
open("out/l.txt","w").write("".join(f"file s{i}.mp4\n" for i in range(4)))
sh(f"{sys.executable} sound.py")
sh(f"ffmpeg -v error -y -f concat -i out/l.txt -i out/mix.wav -vf fade=out:st={t-.7:.3f}:d=0.7 -c:v libx264 -preset fast -crf 16 -c:a aac -b:a 256k -t {t} -movflags +faststart out/sample.mp4")
