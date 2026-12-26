"""voice + original synthesized music + SFX -> audio/mix.wav  (sab kuch yahin bana hai, copyright-free)"""
import json,sys,numpy as np,soundfile as sf,librosa
SR=48000;TL=json.load(open("timeline.json"));N=int(TL["dur"]*SR)+SR;rng=np.random.default_rng(7)
v,s0=sf.read("audio/voice.wav");v=librosa.resample(v.astype(np.float32),orig_sr=s0,target_sr=SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def pluck(m,d=1.2,b=.5):
    t=t_(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+k*2.6))*b**(k-1) for k in range(1,7))*np.minimum(1,t/.004)
def keys(m,d=3):
    t=t_(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*t+.3*np.sin(2*np.pi*f*t)*np.exp(-t*4))*np.exp(-t*(1.1+k*.7))/k**1.7 for k in range(1,5))*np.minimum(1,t/.008)
def pad(ms,d):
    t=t_(d);e=np.minimum(1,t/1.2)*np.minimum(1,(d-t)/1.2);return e*sum(np.sin(2*np.pi*hz(m)*q*t+rng.random()*6) for m in ms for q in(.997,1,1.003))/len(ms)/3
def noise(d,lo,hi):
    n=int(d*SR);F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);F[(f<lo)|(f>hi)]=0;x=np.fft.irfft(F,n);return x/np.max(np.abs(x))
def drum(f,d=.25):t=t_(d);return np.sin(2*np.pi*(f*t+f*.05*(1-np.exp(-t*40))))*np.exp(-t*16)
def add(b,x,at,g=1):
    i=int(at*SR);
    if i<0 or i>=len(b):return
    n=min(len(x),len(b)-i);b[i:i+n]+=x[:n]*g
def fade(b,a=.6,z=1.2):
    n=len(b);t=np.arange(n)/SR;return b*np.minimum(1,t/a)*np.minimum(1,(n/SR-t)/z)
def curious(d):
    b=np.zeros(int(d*SR));q=60/104/2;pr=[[57,60,64,69],[53,57,60,65],[55,59,62,67],[52,56,59,64]];pat=[0,2,1,3,2,1,3,2];i=0
    while i*q<d:
        c=pr[(i//16)%4];add(b,pluck(c[pat[i%8]]+12,.8,.35),i*q,.32)
        if i%8==0:add(b,pluck(c[0]-12,1.6),i*q,.6)
        if i%4==2:add(b,noise(.05,5000,11000)*np.exp(-t_(.05)*70),i*q,.10)
        i+=1
    return fade(b)
def bazaar(d):
    b=np.zeros(int(d*SR));q=60/112/2;sc=[62,64,66,69,71,74,76,78];mel=[0,2,3,4,3,2,5,4,3,2,1,2,0,1,2,3];i=0
    while i*q<d:
        add(b,pluck(sc[mel[i%16]]+(12 if i%32>15 and i%2 else 0),.6,.45),i*q,.34)
        k=i%8
        if k in(0,3,6):add(b,drum(88),i*q,.55)
        if k in(2,4,7):add(b,drum(230,.12),i*q,.3)
        i+=1
    return fade(b,.05,.6)
def tense(d):
    b=pad([38,45,50],d)*.9;i=0
    while i<d:add(b,drum(52,.3),i,.9);add(b,drum(48,.3),i+.28,.6);i+=max(.62,1.15-i/d*.5)
    return fade(b)
def heart(d):
    b=np.zeros(int(d*SR));pr=[[60,64,67,71],[57,60,64,67],[53,57,60,64],[55,59,62,67]];i=0;bar=3.6
    while i*bar<d:
        c=pr[i%4];add(b,pad([n-12 for n in c],bar+1.4),i*bar,.5)
        for j,k in enumerate([0,2,3,1,2,3]):add(b,keys(c[k]+(12 if j in(2,5) else 0),3),i*bar+j*.6,.26)
        i+=1
    return fade(b,1,2.5)
S={s["id"]:s for s in TL["shots"]};mus=np.zeros(N)
def bed(f,a,z,g):x=f(S[z]["end"]-S[a]["start"]);x=x/np.sqrt(np.mean(x**2))*g;add(mus,x,S[a]["start"])
bed(curious,"dawn","doorzoom",.034);bed(tense,"phone1","sink",.036);bed(bazaar,"stuck","push",.026);bed(curious,"route","route",.03)
for k in range(1,6):bed(bazaar,f"g{k}",f"g{k}",.045)
bed(curious,"ask","ask",.03);bed(tense,"call","hand",.036);bed(curious,"open7","open7",.03);bed(heart,"slip","hug",.036);bed(bazaar,"callback","callback",.026);bed(heart,"year","end",.034)
# ducking
h=480;e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));duck=1/(1+np.clip(e/.05,0,1)*.9);mus*=duck
fx=np.zeros(N)
def whoosh(d=.45):x=noise(d,300,5000);t=t_(d);return x[:len(t)]*np.sin(np.pi*t/d)**2
def popx(p=1):t=t_(.11);return np.sin(2*np.pi*(420*p*t+1500*p*t**2))*np.exp(-t*32)
def ding():t=t_(1.1);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*r)*g for f,r,g in((1568,5,.6),(2093,5,.5),(3136,8,.25)))
def cashx():b=np.zeros(int(1.2*SR));add(b,noise(.06,2000,9000)*np.exp(-t_(.06)*50),0,.5);add(b,ding(),.07,.8);return b
def buzz():t=t_(.38);return np.sign(np.sin(2*np.pi*155*t))*.5*np.sin(np.pi*t/.38)**.4
def tick(f=2100):t=t_(.035);return np.sin(2*np.pi*f*t)*np.exp(-t*150)
def thud():t=t_(.5);return np.sin(2*np.pi*(70*t-22*t**2))*np.exp(-t*9)+noise(.5,60,700)[:len(t)]*np.exp(-t*22)*.4
def boom():t=t_(2.2);return np.sin(2*np.pi*(46*t+6*np.exp(-t*5)))*np.exp(-t*2)
last=-1
for t,k in sorted(e for f in sys.argv[1:] for e in json.load(open(f))):
    if k=="pop":
        if t-last<.09:continue
        last=t;add(fx,popx(.9+rng.random()*.35),t,.085)
    elif k=="pencil":x=noise(.22,2500,8000);add(fx,x*np.abs(np.sin(np.arange(len(x))/SR*60)),t,.06)
    else:add(fx,cashx(),t,.13)
A=lambda i:S[i]["start"];D=lambda i:S[i]["end"]-S[i]["start"]
for s in TL["shots"]:
    if s["id"][0]=="g" and s["id"][1:].isdigit():add(fx,whoosh(),s["start"]-.15,.13);add(fx,thud(),s["start"]+.3,.3)
    else:add(fx,whoosh(.3),s["start"]-.12,.035)
for i in("phone1","phone2","cta"):
    a=A(i) if i!="cta" else S["cta"]["lines"][1]["start"]
    for q in(0,.5):add(fx,buzz(),a+q,.07)
for q in(0,.5):add(fx,buzz(),S["call"]["lines"][0]["start"]+2.2+q,.07)
for i in("sink","hand"):
    q=0
    while q<D(i)-.3:add(fx,tick(2100 if int(q*2)%2 else 1700),A(i)+q,.14);q+=.5
for i in("doorzoom","shock"):add(fx,boom(),A(i)+.05,.34)
add(fx,thud(),A("door")+D("door")*.8,.32);add(fx,ding(),A("smile")+D("smile")*.42,.1)
add(fx,whoosh(.7),A("pull")+D("pull")*.5,.16);add(fx,thud(),A("pull")+D("pull")*.5+1.1,.35)
w=noise(D("k2"),900,7000);add(fx,w*.03,A("k2")+D("k2")*.35)
x=noise(D("wash")*.35,300,1800);add(fx,x*(.5+.5*np.sin(np.arange(len(x))/SR*9))*.05,A("wash")+D("wash")*.4)
for i in range(6):add(fx,ding(),A("g4")+.8+i*.22,.05)
for i in range(3):add(fx,ding(),A("callback")+.3+i*.55,.05)
mk=lambda g:np.concatenate([np.zeros(g),mus[:-g]*1.0])
L=v+fx+mus*.85+mk(530)*.35;Rr=v+fx+mus*.85+mk(790)*.35
sf.write("audio/mix.wav",np.stack([L,Rr],1).astype(np.float32),SR,subtype="FLOAT");print("ok",N/SR)
