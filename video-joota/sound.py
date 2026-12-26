"""voice + naya synthesized music + SFX -> audio/mix.wav  (sab yahin bana hai, copyright-free)"""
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

def fade(b,a=.6,z=1.2):
    n=len(b);t=np.arange(n)/SR;return b*np.minimum(1,t/a)*np.minimum(1,(n/SR-t)/z)
# is video ki nayi dhun: marimba + ungli ki chutki + gol bass (dorian)
def mar(m,d=.9):t=t_(d);f=hz(m);return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*3.93*t)*np.exp(-t*22)+.12*np.sin(2*np.pi*f*9.2*t)*np.exp(-t*40))*np.minimum(1,t/.002)
def bass(m,d=.5):t=t_(d);f=hz(m);return np.tanh(1.6*np.sin(2*np.pi*f*t)+.3*np.sin(4*np.pi*f*t))*np.exp(-t*4.5)*np.minimum(1,t/.006)
def snap():x=noise(.09,1500,5200);return x*np.exp(-t_(.09)[:len(x)]*60)
def groove(d,root=50,bpm=96,busy=1):
    b=np.zeros(int(d*SR));q=60/bpm/4;sc=[0,3,5,7,10,12,14,15];mel=[0,None,None,3,None,2,None,None,4,None,3,None,2,None,1,None];bl={0:0,6:0,10:-5,14:-2};i=0
    while i*q<d:
        k=i%16;n=mel[(k+(i//32)*3)%16]
        if n is not None and busy:add(b,mar(root+24+sc[(n+(i//16)%3)%8]),i*q,.3)
        if k in bl:add(b,bass(root-12+bl[k]),i*q,.42)
        if k in(4,12):add(b,snap(),i*q,.2)
        if k%2==0:x=noise(.03,7000,13000);add(b,x*np.exp(-t_(.03)[:len(x)]*120),i*q,.05)
        i+=1
    return fade(b,.3,.9)
L=TL["lines"];C=[l["cut"] for l in L]+[TL["dur"]];mus=np.zeros(N)
def bed(f,a,z,g):x=f(z-a);x=x/np.sqrt(np.mean(x**2))*g;add(mus,x,a)
A=C[4];D4=L[4]["dur"]+.12
P=lambda n,q=0:C[n]+(L[n]["dur"]+.12)*q
CL=json.load(open("out/cl.json"))   # asli clips kab-kab aate hain (scenes.js se)
def sad(d):
    b=np.zeros(int(d*SR));q=.62
    for i in range(int(d/q)+1):
        add(b,keys([62,65,69,74,72,69,65,64][i%8],2.4),i*q,.3)
        if i%8==0:add(b,keys(38+(i//8%2)*3,4),i*q,.4)
    return fade(b,.5,1.2)
# sangeet sirf hook, asli-clip (B-roll) aur aakhri hisse mein; baat-cheet aur hisaab ke dauran nahi
for r,bp,by,a,z in((50,96,0,0,C[1]),(52,104,1,A,A+D4*.62+.6),(50,96,1,C[8],P(10,.42)+.5),(50,100,1,C[20],C[21]+.3),(53,96,1,P(23,.72),C[25]+.4),(50,88,0,C[26]-.3,C[27]+.3),(52,104,1,P(52,.42),C[53]+.3),(53,108,1,P(65,.5),C[66]+.3),(52,104,1,P(71,.38),C[72]+.3),(53,104,1,P(82,.3),C[83]+.3),(50,88,0,C[88],C[89]+.3),(50,96,1,P(90,.1),TL["dur"])):bed(lambda d:groove(d,r,bp,by),a,z,.034)
bed(sad,C[78]-.4,P(78,.55)+1,.03);bed(sad,L[81]["start"]+L[81]["dur"]-1.2,P(82,.3),.03)
h=480;e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));mus*=1/(1+np.clip(e/.05,0,1)*.9)
fx=np.zeros(N)
def whoosh(d=.45):x=noise(d,300,5000);t=t_(d);return x[:len(t)]*np.sin(np.pi*t/d)**2
def popx(p=1):t=t_(.11);return np.sin(2*np.pi*(420*p*t+1500*p*t**2))*np.exp(-t*32)
def ding():t=t_(1.1);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*r)*g for f,r,g in((1568,5,.6),(2093,5,.5),(3136,8,.25)))
def cashx():b=np.zeros(int(1.2*SR));add(b,noise(.06,2000,9000)*np.exp(-t_(.06)*50),0,.5);add(b,ding(),.07,.8);return b
def tick(f=2100):t=t_(.035);return np.sin(2*np.pi*f*t)*np.exp(-t*150)
def thud():t=t_(.5);return np.sin(2*np.pi*(70*t-22*t**2))*np.exp(-t*9)+noise(.5,60,700)[:len(t)]*np.exp(-t*22)*.4
last=-1
for t,k in sorted(e for f in sys.argv[1:] for e in json.load(open(f))):
    if k=="pop":
        if t-last<.09:continue
        last=t;add(fx,popx(.9+rng.random()*.35),t,.085)
    elif k=="pencil":x=noise(.22,2500,8000);add(fx,x*np.abs(np.sin(np.arange(len(x))/SR*60)),t,.06)
    elif k=="thud":add(fx,thud(),t,.42)
    elif k=="tick":add(fx,tick(900),t,.2);add(fx,tick(1300),t+.5,.07)
    elif k=="_":pass
    else:add(fx,cashx(),t,.13)

for i,l in enumerate(L):
    if i and l["sec"]:add(fx,whoosh(),l["cut"]-.15,.11)
    elif i and i!=6:add(fx,whoosh(.26),l["cut"]-.1,.03)
for n,W in CL.items():
    for w in W:
        for q in w[:2]:
            if 0<q<1:add(fx,whoosh(.35),P(int(n),q)-.15,.08)
def shutter(d=1.3):x=noise(d,250,3800);t=np.arange(len(x))/SR;return x*(.35+.65*(np.sin(2*np.pi*17*t)>0))*np.minimum(1,t/.05)*np.minimum(1,(d-t)/.1)
def bell():t=t_(1.5);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*r)*g for f,r,g in((880,3,.5),(1318,3.6,.35),(2217,6,.2)))
def crowd(d):
    x=noise(d,180,900);t=np.arange(len(x))/SR;m=1+.5*np.sin(2*np.pi*.7*t)+.4*np.sin(2*np.pi*1.9*t+1);return x*m*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4)
def grind(d):x=noise(d,700,4200);t=np.arange(len(x))/SR;return (x*.7+.3*np.sin(2*np.pi*118*t))*(1+.35*np.sin(2*np.pi*3.1*t))*np.minimum(1,t/.15)*np.minimum(1,(d-t)/.15)
def railx(d):
    b=np.zeros(int(d*SR));add(b,noise(d,40,260)*.5,0)
    for i in range(int(d/.9)):
        for k in(0,.13):add(b,noise(.1,120,1400)*np.exp(-t_(.1)*45),i*.9+k,.8)
    return fade(b,.8,.8)
add(fx,bell(),P(0,.32),.07);add(fx,shutter(),P(3,.42),.06);add(fx,grind(D4*.27),A,.022);add(fx,crowd(D4*.35),A+D4*.27,.04)
add(fx,crowd(C[10]-C[8]),C[8],.03);add(fx,railx(C[20]+(C[21]-C[20])*.36-C[10]),C[10],.02);add(fx,crowd(C[24]-C[21]),C[21],.018);add(fx,crowd(C[25]-P(24,.5)),P(24,.5),.03)
add(fx,crowd(C[60]-C[58]),C[58],.03);add(fx,crowd(C[66]-C[63]),C[63],.02);add(fx,crowd(C[89]-C[88]),C[88],.035);add(fx,shutter(),C[79]+.1,.05)
def crumble(d=1.2):
    b=np.zeros(int(d*SR))
    for i in range(60):add(b,noise(.03,700,6000)*np.exp(-t_(.03)*90),rng.random()**1.6*d,.3+rng.random()*.6)
    return b
add(fx,crumble(),P(38,.62),.07);add(fx,crumble(1.8),C[40]+.1,.09);add(fx,crumble(1.5),P(76,.72),.08)
for n in(31,37,44):
    t=t_(1.6);add(fx,np.tanh(1.5*np.sin(2*np.pi*55*t)+np.sin(2*np.pi*58.3*t))*np.exp(-t*2.6),C[n],.16)
w=t_(.7);add(fx,np.sin(2*np.pi*(520*w-230*w**2))*np.exp(-w*3)*.6,C[2]+L[2]["dur"]*.55,.05)
mk=lambda g:np.concatenate([np.zeros(g),mus[:-g]])
out=np.stack([v+fx+mus*.85+mk(530)*.35,v+fx+mus*.85+mk(790)*.35],1).astype(np.float32)
sf.write("audio/mix.wav",out,SR,subtype="FLOAT");print("ok",N/SR)
