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
# naya sangeet: raag jaisi dhun, sitar-type taar + tabla (pichhle video se alag)
def sitar(m,d=1.6):
    t=t_(d);f=hz(m)*(1+.012*np.exp(-t*14));ph=2*np.pi*np.cumsum(f)/SR;return sum(np.sin(ph*k)*np.exp(-t*(2.2+k*.9))/k**.75 for k in range(1,12))*np.minimum(1,t/.003)*.5
def dhaa(b,at,g=1):add(b,drum(74,.32),at,g);add(b,drum(310,.08),at,g*.35)
def naa(b,at,g=1):add(b,drum(390,.09),at,g*.6)
def intrigue(d):
    b=pad([45,52],d)*.5;q=60/88/2;sc=[57,58,61,62,64,65,69,70];mel=[0,None,2,None,3,4,None,2,1,None,0,None,4,3,2,None];i=0
    while i*q<d:
        n=mel[i%16]
        if n is not None:add(b,sitar(sc[n]),i*q,.3)
        if i%8==0:dhaa(b,i*q,.5)
        if i%8 in(3,6):naa(b,i*q,.3)
        i+=1
    return fade(b,.8,1.5)
def trade(d):
    b=np.zeros(int(d*SR));q=60/100/2;sc=[60,62,64,67,69,72,74,76];mel=[0,2,3,None,4,3,2,None,1,2,4,None,5,4,3,2];i=0
    while i*q<d:
        n=mel[i%16]
        if n is not None:add(b,sitar(sc[n]+(0 if i%32<16 else 12),1),i*q,.26)
        k=i%8
        if k in(0,3,5):dhaa(b,i*q,.5)
        if k in(2,4,6,7):naa(b,i*q,.35)
        i+=1
    return fade(b,.4,1)
def dread(d):
    b=pad([36,43,44],d)*1.0;i=0
    while i<d:add(b,drum(46,.4),i,.8);add(b,drum(43,.35),i+.3,.5);i+=1.25
    return fade(b,1,1.5)
def warm(d):
    b=np.zeros(int(d*SR));pr=[[62,66,69,74],[59,62,66,71],[55,59,62,67],[57,61,64,69]];i=0;bar=4.0
    while i*bar<d:
        c=pr[i%4];add(b,pad([n-12 for n in c[:3]],bar+1.4),i*bar,.55)
        for j,k in enumerate([0,1,2,3,2,1]):add(b,keys(c[k],3),i*bar+j*.66,.24)
        i+=1
    return fade(b,1.2,2.5)
L=TL["lines"];C=[l["cut"] for l in L]+[TL["dur"]];mus=np.zeros(N)
def bed(f,a,z,g):x=f(C[z+1]-C[a]);x=x/np.sqrt(np.mean(x**2))*g;add(mus,x,C[a])
# sangeet sirf zaroori hisson mein; baaki jagah sirf awaaz + effects
bed(intrigue,0,3,.036);bed(trade,13,14,.028);bed(intrigue,31,32,.032);bed(trade,37,38,.026);bed(dread,40,40,.036);bed(trade,47,48,.034);bed(dread,54,57,.032);bed(dread,61,67,.034);bed(intrigue,74,75,.032);bed(warm,80,88,.034);bed(warm,93,93,.036)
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
    elif k=="thud":add(fx,thud(),t,.42)
    elif k=="_":pass
    else:add(fx,cashx(),t,.13)
fxl=lambda n,f=0:L[n]["start"]+L[n]["dur"]*f
for i,l in enumerate(L):
    if i and l["sec"]:add(fx,whoosh(),l["cut"]-.15,.11)
    elif i and i not in(23,24):add(fx,whoosh(.26),l["cut"]-.1,.028)
def crow(d):x=noise(d,500,2600);return x*np.exp(-t_(d)[:len(x)]*2)
def shutter(d=1.3):x=noise(d,250,3800);t=np.arange(len(x))/SR;return x*(.35+.65*(np.sin(2*np.pi*17*t)>0))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1)
def bell():t=t_(1.5);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*r)*g for f,r,g in((880,3,.5),(1318,3.6,.35),(2217,6,.2)))
add(fx,shutter(),fxl(0,.55),.055);add(fx,shutter(),C[67]+.3,.085);add(fx,thud(),C[67]+1.65,.4);add(fx,shutter(),C[87]+.05,.05)
for q in(0,.13,.26,.39,.8,.93,1.06,1.19):add(fx,bell()[:int(.12*SR)]*np.linspace(1,0,int(.12*SR)),C[26]+.1+q,.09)
for n in(37,43):
    d=min(4,C[n+1]-C[n]);t=t_(d);e=(np.sin(2*np.pi*48*t+2*np.sin(2*np.pi*24*t))+noise(d,60,500)[:len(t)]*.5)*np.sin(np.pi*t/d)**.5;add(fx,e,C[n],.055)
for n in(15,20):add(fx,thud(),C[n]+.25,.3)
for q in(0,.5):add(fx,buzz(),C[63]-.55+q*.5,.04)
for n in(2,81):add(fx,boom(),C[n]+.1,.3)
q=0
while q<C[33]-C[32]-.2:add(fx,tick(2100 if int(q*2)%2 else 1700),C[32]+q,.09);q+=.5
q=0
while q<C[61]-C[60]-.2:x=np.sin(2*np.pi*(700*t_(.09)+2600*t_(.09)**2))*np.exp(-t_(.09)*40);add(fx,x,C[60]+q,.05);q+=.37
w=noise(C[63]-C[62],120,700);add(fx,w*np.sin(np.pi*np.arange(len(w))/len(w)),C[62],.05)
x=noise(1.0,1500,6000);add(fx,x*np.abs(np.sin(np.arange(len(x))/SR*22)),fxl(86,.12),.045)
add(fx,bell(),C[87]+.5,.07);add(fx,bell(),C[70]+.05,.06);add(fx,bell(),C[71]+.05,.06);add(fx,bell(),C[72]+.05,.06);add(fx,bell(),C[73]+.05,.06)
mk=lambda g:np.concatenate([np.zeros(g),mus[:-g]*1.0])
Lc=v+fx+mus*.85+mk(530)*.35;Rr=v+fx+mus*.85+mk(790)*.35
sf.write("audio/mix.wav",np.stack([Lc,Rr],1).astype(np.float32),SR,subtype="FLOAT");print("ok",N/SR)
