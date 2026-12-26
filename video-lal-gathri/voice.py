"""script.txt -> audio/voice.wav, timeline.json, subtitles.srt (Supertonic, free, offline)"""
import json,re,os,sys,numpy as np,soundfile as sf
from supertonic import TTS
V={"N":("M1",1.06),"K":("M5",1.0),"R":("M3",1.05),"S":("M4",1.18),"M":("F2",0.95)}
os.makedirs("audio",exist_ok=True)
tts=TTS(auto_download=True);SR=tts.sample_rate
def trim(a):
    e=np.abs(a);i=np.where(e>.012)[0];return a[max(0,i[0]-int(.03*SR)):i[-1]+int(.09*SR)]
out=[np.zeros(int(.4*SR),np.float32)];t=.4;shots=[];n=0;srt=[]
for raw in open("script.txt",encoding="utf8"):
    raw=raw.strip()
    if not raw or raw[0]=="#":continue
    if raw[0]=="@":shots.append(dict(id=raw[1:],start=t if n else 0,lines=[]));continue
    p=raw.split("|");sp,tx=p[0],p[1];gap=float(p[2]) if len(p)>2 else .28
    v,s=V[sp];w,_=tts.synthesize(tx,voice_style=tts.get_voice_style(voice_name=v),lang="hi",speed=s,total_steps=12)
    a=trim(np.asarray(w).reshape(-1).astype(np.float32));a=a*(.09/np.sqrt(np.mean(a[np.abs(a)>.01]**2)))
    f=int(.008*SR);a[:f]*=np.linspace(0,1,f);a[-f*3:]*=np.linspace(1,0,f*3)
    sf.write(f"audio/l{n:03d}.wav",a,SR);d=len(a)/SR
    h=SR//30;env=[round(float(min(1,np.sqrt(np.mean(a[i:i+h]**2))*6)),2) for i in range(0,len(a),h)]
    shots[-1]["lines"].append(dict(n=n,sp=sp,text=tx,start=round(t,3),dur=round(d,3),env=env))
    out+=[a,np.zeros(int(gap*SR),np.float32)];t+=d+gap;n+=1
for i,s in enumerate(shots):
    if i:s["start"]=round(s["lines"][0]["start"]-.12,3)
for i,s in enumerate(shots):s["end"]=shots[i+1]["start"] if i+1<len(shots) else round(t,3)
sf.write("audio/voice.wav",np.clip(np.concatenate(out),-1,1),SR)
json.dump(dict(dur=round(t,3),shots=shots),open("timeline.json","w"),ensure_ascii=False)
def ts(x):return "%02d:%02d:%02d,%03d"%(x//3600,x//60%60,x%60,x*1000%1000)
k=1;o=[]
for s in shots:
    for l in s["lines"]:
        parts=[x.strip() for x in re.findall(r"[^।?!]+[।?!]*",l["text"]) if x.strip()];T=sum(map(len,parts));c=l["start"]
        for x in parts:
            d=l["dur"]*len(x)/T;o.append(f"{k}\n{ts(c)} --> {ts(c+d)}\n{x}\n");c+=d;k+=1
open("subtitles.srt","w",encoding="utf8").write("\n".join(o));print("duration",t,"lines",n,"shots",len(shots))
