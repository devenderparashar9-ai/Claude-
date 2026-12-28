"""audio/rNNN.wav -> audio/voice.wav, timeline.json, subtitles.srt   (--mock: jo line nahi bani uski jagah khaali)"""
import json,re,os,sys,numpy as np,soundfile as sf,librosa
SR=48000;raw=[l.strip() for l in open("script.txt",encoding="utf8") if l.strip() and l[0]!="#"];out=[np.zeros(int(.4*SR),np.float32)];t=.4;L=[];n=0;sec=None
for l in raw:
    if l[0]=="@":sec=l[1:];continue
    sp,tx,gap=l.split("|")[:3];gap=float(gap);q=l.split("|");id=int(q[4]) if len(q)>4 else n;f=f"audio/r{id:03d}.wav"
    if os.path.exists(f):
        a,_=librosa.load(f,sr=SR);e=np.sqrt(np.convolve(a**2,np.ones(960)/960,"same"));i=np.where(e>.012*max(1,e.max()/.25))[0];a=a[max(0,i[0]-int(.04*SR)):i[-1]+int(.12*SR)];a=a*(.09/np.sqrt(np.mean(a[np.abs(a)>.01]**2)));a[:480]*=np.linspace(0,1,480);a[-2400:]*=np.linspace(1,0,2400)
    else:assert "--mock" in sys.argv,f;a=np.zeros(int((len(tx)/13.5+.3)*SR),np.float32)
    h=SR//30;env=[round(float(min(1,np.sqrt(np.mean(a[i:i+h]**2))*6)),2) for i in range(0,len(a),h)];d=len(a)/SR
    L.append(dict(n=n,id=id,sp=sp,text=tx,start=round(t,3),cut=0 if n==0 else round(t-.12,3),dur=round(d,3),env=env,sec=sec));sec=None;out+=[a,np.zeros(int(gap*SR),np.float32)];t+=d+gap;n+=1
sf.write("audio/voice.wav",np.clip(np.concatenate(out),-1,1),SR);json.dump(dict(dur=round(t,3),lines=L),open("timeline.json","w"),ensure_ascii=False)
ts=lambda x:"%02d:%02d:%02d,%03d"%(x//3600,x//60%60,x%60,x*1000%1000);k=1;o=[]
for l in L:
    P=[x.strip() for x in re.findall(r"[^।?!]+[।?!]*",l["text"]) if x.strip()];T=sum(map(len,P));c=l["start"]
    for x in P:d=l["dur"]*len(x)/T;o.append(f"{k}\n{ts(c)} --> {ts(c+d)}\n{x}\n");c+=d;k+=1
open("subtitles.srt","w",encoding="utf8").write("\n".join(o));print("duration",round(t,1),"lines",n)
