"""Voice + ducked music + synthesised sound effects -> WORKDIR/mix.wav"""
import sys,json,subprocess,numpy as np,soundfile as sf
D=sys.argv[1]; R=48000; END=268.4; N=int(END*R); rng=np.random.default_rng(3)
def load(p,ss=0,t=None,af="anull"):
    c=["ffmpeg","-v","error","-ss",str(ss)]+(["-t",str(t)] if t else [])+["-i",p,"-af",af,"-ac","2","-ar",str(R),"-f","f32le","-"]
    return np.frombuffer(subprocess.run(c,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
def put(b,a,t,g=1.):
    i=int(t*R); n=min(len(a),N-i)
    if n>0: b[i:i+n]+=a[:n]*g
V="highpass=f=70,equalizer=f=250:t=q:w=1:g=-1.5,equalizer=f=3500:t=q:w=1:g=1.5,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120,loudnorm=I=-16:TP=-1.5:LRA=9"
voice=np.zeros((N,2),np.float32); put(voice,load(D+"/vo/a.mp3",af=V),.5); put(voice,load(D+"/vo/b.mp3",af=V),54.5)
mus=np.zeros((N,2),np.float32)
# track, source-in, start, end (different mood per chapter, royalty-free)
for f,ss,a,b in [("Impact Prelude",0,0,55),("Crypto",0,54,189.5),("Echoes of Time v2",20,188.2,235.5),("Inspired",0,234.5,END)]:
    x=load(f"{D}/music/{f}.mp3",ss,b-a); x*=.09/np.sqrt((x**2).mean()); n=len(x); fi,fo=int(1.0*R),int(1.6*R)
    x[:fi]*=np.linspace(0,1,fi)[:,None]; x[-fo:]*=np.linspace(1,0,fo)[:,None]; put(mus,x,a)
h=R//20; e=np.sqrt((voice**2).mean(1)[:N//h*h].reshape(-1,h).mean(1)); act=(e>.012).astype(float)
g=np.zeros(len(act)); s=0
for i,a in enumerate(act): s+=(a-s)*(.5 if a>s else .06); g[i]=s
g=np.interp(np.arange(N)/h,np.arange(len(g)),g); mus*=(1.0-.70*g)[:,None]
def noise(n,lo,hi):
    F=np.fft.rfft(rng.standard_normal(n)); q=np.fft.rfftfreq(n,1/R); F[(q<lo)|(q>hi)]=0; x=np.fft.irfft(F,n); return x/np.abs(x).max()
st=lambda x:np.repeat(x[:,None],2,1).astype(np.float32)
t=np.arange(int(.9*R))/R; boom=st(np.sin(2*np.pi*(42*t+9*(1-np.exp(-t*14))))*np.exp(-t*5)+.35*noise(len(t),60,900)*np.exp(-t*30))
t=np.arange(int(.38*R))/R; wh=st(noise(len(t),500,5500)*np.sin(np.pi*t/.38)**2)
t=np.arange(int(.10*R))/R; pop=st(np.sin(2*np.pi*(700*t-1800*t*t))*np.exp(-t*45))
t=np.arange(int(2.0*R))/R; rise=st(noise(len(t),300,4000)*(t/2)**3)
fx=np.zeros((N,2),np.float32)
for a,k in json.load(open(D+"/sfx.json")):
    if k=='s': put(fx,boom,a,.34); put(fx,wh,max(0,a-.16),.10)
    else: put(fx,wh,max(0,a-.05),.09); put(fx,pop,a+.1,.10)
for a in (21.1,37.1,49.6,187): put(fx,rise,a,.13)
sf.write(D+"/mix_raw.wav",voice+mus+fx,R,subtype="FLOAT")
subprocess.run(["ffmpeg","-v","error","-y","-i",D+"/mix_raw.wav","-af","loudnorm=I=-14:TP=-1.2:LRA=11,afade=t=out:st=267.4:d=1","-ar",str(R),D+"/mix.wav"],check=True)
r=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9); k=np.interp(np.arange(N)/h,np.arange(len(act)),act)>.5
print("voice dB",r(voice[k]),"music under voice",r(mus[k]),"music in gaps",r(mus[~k]),"peak raw",np.abs(voice+mus+fx).max())
