"""plan.json + clips' own ambience + voice takes -> out/mix.wav.
Music only in the hook and the closing beat; everything is synthesised here."""
import json,glob,subprocess,numpy as np,soundfile as sf,librosa
SR=48000;P=json.load(open("plan.json"));N=int(P["dur"]*SR);rng=np.random.default_rng(21)
T=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def add(b,x,at,g=1):
    i=max(0,int(at*SR));n=min(len(x),len(b)-i)
    if n>0:b[i:i+n]+=x[:n]*g
def noise(d,lo,hi):
    n=int(d*SR);F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);F[(f<lo)|(f>hi)]=0;x=np.fft.irfft(F,n);return x/np.abs(x).max()
def piano(m,d=3.5):
    t=T(d);return sum(np.sin(2*np.pi*hz(m)*k*(1+.0003*k*k)*t)*np.exp(-t*(1+.8*k))/k**1.5 for k in range(1,7))*np.minimum(1,t/.006)
def drone(ms,d):
    t=T(d);e=np.minimum(1,t/1.5)*np.minimum(1,(d-t)/1.5);return e*(1+.25*np.sin(2*np.pi*.23*t))*sum(np.sin(2*np.pi*hz(m)*q*t) for m in ms for q in(.998,1.002))/len(ms)/2
def whoosh(d=.5):t=T(d);return noise(d,300,5000)*np.sin(np.pi*t/d)**3
def boom(d=1.6):t=T(d);return np.sin(2*np.pi*(38*t+9*(1-np.exp(-t*9))))*np.exp(-t*3)
def ding():t=T(.9);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*7) for f in(1318,1976,2637))/3
v=np.zeros(N);fx=np.zeros(N);mus=np.zeros(N);amb=np.zeros(N)
for s in P["scenes"]:
    x,r=librosa.load(s["voice"],sr=SR);x=librosa.effects.trim(x,top_db=38)[0];x=x*.085/np.sqrt(np.mean(x[np.abs(x)>.01]**2));add(v,x,s["vo_at"])
    a=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",glob.glob(P["clips"]+"/"+s["clip"]+"*")[0],"-ac","1","-ar",str(SR),"-f","f32le","-"],capture_output=True).stdout,np.float32)
    a=a[int(s["in"]*SR):int((s["in"]+s["len"])*SR)].copy();a=np.clip(a,-.25,.25);a*=s["amb"]/np.sqrt(np.mean(a**2)+1e-9);k=int(.12*SR);a[:k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k);add(amb,a,s["at"])
S=P["scenes"]
def phrase(at,d,notes,g):
    add(mus,drone([38,45],d),at,g)
    for t,m in notes:add(mus,piano(m),at+t,g*.8)
phrase(0,S[1]["at"]+.4,[(.2,62),(1.7,65),(3.2,64),(4.7,57),(6.2,60)],.09)
e=S[3]["vo_end"];phrase(e-2.6,P["dur"]-e+2.6,[(.1,57),(1.4,60),(2.7,62),(3.6,50)],.10)
for s in S[1:]:add(fx,whoosh(),s["at"]-.27,.13)
add(fx,boom(),0,.35);add(fx,boom(),S[3]["at"],.4)
for t in P["dings"]:add(fx,ding(),t,.10)
env=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));duck=1/(1+np.clip(env/.05,0,1)*1.3)
m=v+fx+(mus+amb)*duck;w=np.minimum(1,(N-np.arange(N))/SR/.8);d=lambda n:np.concatenate([np.zeros(n),mus[:-n]])*duck*.35
sf.write("out/raw.wav",np.stack([(m+d(530))*w,(m+d(790))*w],1).astype(np.float32),SR,subtype="FLOAT")
subprocess.run("ffmpeg -v error -y -i out/raw.wav -af loudnorm=I=-14:TP=-1.5:LRA=11,aresample=48000 out/mix.wav",shell=True,check=True)
