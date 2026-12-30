import numpy as np,subprocess
from scipy.io import wavfile
from scipy.signal import butter,sosfilt,sosfiltfilt,fftconvolve
from tl import *
R=48000; N=int(END*R); rng=np.random.default_rng(7)
def bp(x,lo,hi,o=2): return sosfilt(butter(o,[lo,hi],"bandpass",fs=R,output="sos"),x)
db=lambda d:10**(d/20)
den={c:wavfile.read(f"dfn/out/{c}48.wav")[1].astype(float)/32768 for c in "ABC"}
raw={c:wavfile.read(f"an/{c}48.wav")[1].astype(float)/32768 for c in "ABC"}
vo=np.zeros(N)
for (c,a,b,g),t in zip(P,T):
    x=den[c][int(a*R):int(b*R)].copy(); n=int(.018*R); f=np.linspace(0,1,n); x[:n]*=f; x[-n:]*=f[::-1]
    e=np.array([np.sqrt((x[i:i+2400]**2).mean()) for i in range(0,len(x)-2400,2400)]); x*=db(-20)/np.sqrt((e[e>db(-45)]**2).mean()); k=int(t*R); vo[k:k+len(x)]+=x
wavfile.write("vo0.wav",R,(np.clip(vo,-1,1)*32767).astype(np.int16))
subprocess.run(["ffmpeg","-v","error","-y","-i","vo0.wav","-af","highpass=f=95,equalizer=f=280:t=q:w=1.1:g=-2,equalizer=f=3200:t=q:w=1:g=3,deesser=i=0.35,acompressor=threshold=-24dB:ratio=3:attack=6:release=120:makeup=4dB,alimiter=limit=0.8","-ar","48000","vo1.wav"],check=True)
vo=wavfile.read("vo1.wav")[1].astype(float)/32768; vo=np.pad(vo,(0,max(0,N-len(vo))))[:N]
sfx=np.zeros((N,2))
def put(x,t,g=0,pan=0):
    k=int(t*R)
    if k<0: x=x[-k:]; k=0
    x=x[:N-k]*db(g); sfx[k:k+len(x),0]+=x*(1-max(pan,0)); sfx[k:k+len(x),1]+=x*(1+min(pan,0))
def tt(d): return np.arange(int(d*R))/R
def whoosh(d=.42):
    t=tt(d); n=rng.normal(size=len(t)); o=np.zeros(len(t)); u=t/d
    for lo,hi,c in ((250,700,.25),(700,1800,.5),(1800,5000,.72)): o+=bp(n,lo,hi)*np.exp(-((u-c)/.2)**2)
    return o/np.abs(o).max()*np.sin(np.pi*u)
def impact():
    t=tt(1.1); f=38+75*np.exp(-t*16); s=np.sin(2*np.pi*np.cumsum(f)/R)*np.exp(-t*4.5); return .9*s+.35*bp(rng.normal(size=len(t)),200,3500)*np.exp(-t*32)
def pop(f=620):
    t=tt(.09); return np.sin(2*np.pi*np.cumsum(f*(1+1.1*t/.09))/R)*np.exp(-t*45)
def ding(f=1318):
    t=tt(1.2); return sum(a*np.sin(2*np.pi*f*m*t)*np.exp(-t*d) for m,a,d in ((1,.6,4),(2.01,.25,7),(3.02,.12,10)))
def riser(d):
    t=tt(d); return bp(rng.normal(size=len(t)),900,6000)*(t/d)**3
def nat(c,a,b,g,f=.12):
    x=raw[c][int(a*R):int(b*R)].copy(); x=sosfilt(butter(2,140,"highpass",fs=R,output="sos"),x); n=int(min(f,(b-a)/3)*R); w=np.linspace(0,1,n); x[:n]*=w; x[-n:]*=w[::-1]; return x/np.sqrt((x**2).mean())*db(g)
def loop(c,a,b,d,g):
    s=nat(c,a,b,g,.2); st=int((b-a-.2)*R); o=np.zeros(int(d*R)+len(s))
    for k in range(0,int(d*R),st): o[k:k+len(s)]+=s
    o=o[:int(d*R)]; n=int(.12*R); w=np.linspace(0,1,n); o[:n]*=w; o[-n:]*=w[::-1]; return o
put(impact(),0,-5); put(whoosh(.3),.85,-15); put(impact(),1.5,-9); put(riser(1.0),1.9,-22); put(impact(),HOOK,-13)
# real sounds from the user's own footage
put(nat("A",11.9,12.9,-27),.9); put(nat("A",11.9,12.9,-34),S[5][0])
put(loop("B",51.55,52.3,1.3,-27),1.6); put(loop("B",51.55,52.3,1.6,-27),S[15][0]-.05); put(loop("B",51.55,52.3,3.1,-36),S[22][0])
stir=nat("C",12.15,14.35,-28); put(stir[:int(.95*R)],S[28][0]-.75); put(stir[:int(1.9*R)]*db(-7),S[28][0]+.1); put(nat("C",27.3,28.0,-29),T[15]-.62)
pan=.4
for i,s in enumerate(S):
    if "w" in s[8] and s[0]>1: pan=-pan; put(whoosh(.36),s[0]-.2,-21,pan)
for (n,ti,a,b) in ST: put(ding(1175+n*70),a+.03,-27)
for t0 in (S[13][0]+.57,S[17][0]+.32,S[26][0]+.47,S[31][0]+.57): put(pop(),t0,-19)
put(impact(),T[15]-.02,-17)
for d,f in ((.12,560),(.78,700),(1.5,620),(1.8,780)): put(pop(f),CT+d,-19)
put(ding(1568),CT+.95,-23)
m=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-ss","5","-i","mus/bechillin.mp3","-t",str(END+.1),"-af","highpass=f=45","-ar","48000","-ac","2","-f","f32le","-"],capture_output=True).stdout,np.float32).reshape(-1,2)[:N].astype(float)
m*=db(-21)/np.sqrt((m**2).mean())
sp=np.zeros(N)
for (c,a,b,g),t in zip(P,T): sp[int(max(t-.12,0)*R):int((t+b-a+.2)*R)]=1
w=int(.28*R); sp=np.convolve(np.pad(sp,(w//2,w//2),"edge")[::48],np.ones(w//48)/(w//48),"same"); sp=np.interp(np.arange(N),(np.arange(len(sp))*48-w//2),sp)
mg=db(1-12.5*sp); mg[-int(.9*R):]*=np.linspace(1,0,int(.9*R)); mix=vo[:,None]*.95+sfx+m*mg[:,None]
wavfile.write("mix0.wav",R,(np.clip(mix*.6,-1,1)*32767).astype(np.int16))
subprocess.run("ffmpeg -v error -y -i mix0.wav -af loudnorm=I=-14:TP=-1.5:LRA=9,alimiter=limit=0.84:level=0 -ar 48000 mix.wav",shell=True,check=True)
v=sp>.9; r=lambda x:20*np.log10(np.sqrt((x**2).mean()))
print("speech vo",r(vo[v]),"music under",r((m*mg[:,None])[v]),"music gaps",r((m*mg[:,None])[sp<.1]),"sfx in speech",r(sfx[v]))
