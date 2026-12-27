"""voice + naya synthesized music + SFX -> audio/mix.wav (sab yahin bana hai, copyright-free)"""
import json,sys,numpy as np,soundfile as sf,librosa
SR=48000;TL=json.load(open("timeline.json"));N=int(TL["dur"]*SR)+SR;rng=np.random.default_rng(11)
v,s0=sf.read("audio/voice.wav");v=librosa.resample(v.astype(np.float32),orig_sr=s0,target_sr=SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
t_=lambda d:np.arange(int(d*SR))/SR
hz=lambda m:440*2**((m-69)/12)
def noise(d,lo,hi):
    n=int(d*SR);F=np.fft.rfft(rng.standard_normal(n));f=np.fft.rfftfreq(n,1/SR);F[(f<lo)|(f>hi)]=0;x=np.fft.irfft(F,n);return x/np.max(np.abs(x))
def add(b,x,at,g=1):
    i=int(at*SR)
    if i<0 or i>=len(b):return
    n=min(len(x),len(b)-i);b[i:i+n]+=x[:n]*g
def fade(b,a=.4,z=1.):
    n=len(b);t=np.arange(n)/SR;return b*np.minimum(1,t/a)*np.minimum(1,(n/SR-t)/z)
# dhun: santoor jaisi chot + tabla (dha/na/tin) + halka tanpura
def san(m,d=1.3):t=t_(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*(1+.0006*k*k)*dt*t+k)*np.exp(-t*(2.6+k*1.5))/k**1.1 for k in range(1,8) for dt in(.9985,1.0015))*np.minimum(1,t/.0015)*.5
def na():t=t_(.22);return (np.sin(2*np.pi*392*t)+.6*np.sin(2*np.pi*785*t)+.3*np.sin(2*np.pi*1180*t))*np.exp(-t*24)+noise(.22,2000,7000)[:len(t)]*np.exp(-t*160)*.6
def ge():t=t_(.5);return np.sin(2*np.pi*(78*t+26*.09*(1-np.exp(-t/.09))))*np.exp(-t*7)
def ti():t=t_(.07);return noise(.07,900,4200)[:len(t)]*np.exp(-t*70)
def tan(d,r):
    t=t_(d);return sum(np.sin(2*np.pi*hz(r+o)*k*t+rng.random()*6)/k**1.3*(1+.35*np.sin(2*np.pi*(.21+.05*k)*t+k)) for o in(0,7,12) for k in range(1,6))/6
def groove(d,root=49,bpm=92,drum=1):
    b=tan(d,root)*.10;q=60/bpm/4;sc=[0,1,4,5,7,8,11,12];M=[0,None,2,None,3,2,None,1,None,2,None,4,None,3,2,None, 4,None,5,4,None,3,None,2,None,3,2,1,None,0,None,None];i=0
    while i*q<d:
        k=i%16;sw=q*.14*(i%2);n=M[i%32]
        if n is not None:add(b,san(root+24+sc[n]),i*q+sw,.26)
        if drum:
            if k in(0,6,10):add(b,ge(),i*q+sw,.55)
            if k in(0,4,7,12,14):add(b,na(),i*q+sw,.17)
            elif k%2:add(b,ti(),i*q+sw,.07)
        i+=1
    return fade(b)
L=TL["lines"];C=[l["cut"] for l in L]+[TL["dur"]];mus=np.zeros(N);P=lambda n,q=0:C[n]+(L[n]["dur"]+.12)*q
def bed(a,z,g,**k):x=groove(z-a,**k);add(mus,x/np.sqrt(np.mean(x**2))*g,a)
# sangeet sirf intro, asli clip aur aakhri suspense mein
bed(0,C[1]+.4,.034);bed(C[11]-.3,P(11,.44)+.6,.036,bpm=100);bed(C[12]-.3,TL["dur"],.032,root=45,bpm=76,drum=0)
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));mus*=1/(1+np.clip(e/.05,0,1)*.9)
fx=np.zeros(N)
def whoosh(d=.45):x=noise(d,300,5000);t=t_(d);return x[:len(t)]*np.sin(np.pi*t/d)**2
def popx(p=1):t=t_(.11);return np.sin(2*np.pi*(420*p*t+1500*p*t**2))*np.exp(-t*32)
def cashx():
    b=np.zeros(int(1.2*SR));add(b,noise(.06,2000,9000)*np.exp(-t_(.06)*50),0,.5);t=t_(1.1);add(b,sum(np.sin(2*np.pi*f*t)*np.exp(-t*r)*g for f,r,g in((1568,5,.6),(2093,5,.5),(3136,8,.25))),.07,.8);return b
def thud():t=t_(.5);return np.sin(2*np.pi*(70*t-22*t**2))*np.exp(-t*9)+noise(.5,60,700)[:len(t)]*np.exp(-t*22)*.4
last=-1
for t,k in sorted(e for f in sys.argv[1:] for e in json.load(open(f))):
    if k=="pop":
        if t-last<.09:continue
        last=t;add(fx,popx(.9+rng.random()*.35),t,.085)
    elif k=="pencil":x=noise(.5,1500,6000);add(fx,x*np.sin(np.pi*np.arange(len(x))/len(x))**2,t,.07)
    elif k=="thud":add(fx,thud(),t,.4)
    elif k=="cash":add(fx,cashx(),t,.12)
for i,l in enumerate(L):
    if i:add(fx,whoosh(.45 if l["sec"] else .26),l["cut"]-.13,.10 if l["sec"] else .03)
for n,q in((0,.25),(0,.53),(5,.3),(6,.42),(11,.44)):add(fx,whoosh(.35),P(n,q)-.15,.08)
# mohalle ki hansi: ek hi hansi ko alag pitch/der se
h,s1=sf.read("audio/laugh.wav");h=librosa.resample(h.astype(np.float32),orig_sr=s1,target_sr=SR);h=librosa.effects.trim(h,top_db=30)[0];h*=.09/np.sqrt(np.mean(h**2))
A=L[1]["start"]+L[1]["dur"]
for st,dl,g in((0,.05,.7),(4.5,.16,.42),(-2,.3,.45),(6.5,.42,.32)):
    x=librosa.effects.pitch_shift(h,sr=SR,n_steps=st)[:int(2.4*SR)];x=x*np.minimum(1,(len(x)-np.arange(len(x)))/SR/.5);add(fx,x,A+dl,g)
def crowd(d):x=noise(d,180,900);t=np.arange(len(x))/SR;return x*(1+.5*np.sin(2*np.pi*.7*t)+.4*np.sin(2*np.pi*1.9*t+1))*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4)
def water(d):x=noise(d,200,1600);t=np.arange(len(x))/SR;return x*(.5+.5*np.sin(2*np.pi*.8*t)**2)*np.minimum(1,t/.2)*np.minimum(1,(d-t)/.3)
add(fx,crowd(P(11,.44)-C[11]),C[11],.04);add(fx,water(C[6]-P(5,.3)),P(5,.3),.05)
def hb():
    b=np.zeros(SR);t=t_(.3);k=np.sin(2*np.pi*(62*t-30*t**2))*np.exp(-t*14);add(b,k,0);add(b,k,.24,.7);return b
for i in range(9):
    if P(12,.45)+i*.95<TL["dur"]-.6:add(fx,hb(),P(12,.45)+i*.95,.2)
mk=lambda g:np.concatenate([np.zeros(g),mus[:-g]])
sf.write("audio/mix.wav",np.stack([v+fx+mus*.85+mk(530)*.35,v+fx+mus*.85+mk(790)*.35],1).astype(np.float32),SR,subtype="FLOAT");print("ok",N/SR)
