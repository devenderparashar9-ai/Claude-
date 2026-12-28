import numpy as np,soundfile as sf,subprocess
from scipy.signal import butter,sosfilt,sosfiltfilt
from plan import *
SR=44100;N=int(TOTAL*SR);v=np.zeros((N,2));rng=np.random.default_rng(3)
def bp(x,a,b): return sosfilt(butter(2,[a,b],"bandpass",fs=SR,output="sos"),x,axis=0)
for i,s in enumerate(SEG):
    if i==5: continue
    a,_=sf.read(f"dm/htdemucs/d_{s[0]}/vocals.wav");a=a[int(s[1]*SR):int(s[2]*SR)].copy()
    a=sosfilt(butter(2,85,"highpass",fs=SR,output="sos"),a,axis=0)
    w=2205;e=np.array([np.sqrt((a[k:k+w]**2).mean()) for k in range(0,len(a)-w,w)]);act=e[e>10**(-32/20)]
    a*=10**(-17/20)/np.sqrt((act**2).mean())
    f=int(.012*SR);a[:f]*=np.linspace(0,1,f)[:,None];a[-f:]*=np.linspace(1,0,f)[:,None]
    p=int(T0[i]*SR);a=a[:N-p];v[p:p+len(a)]+=a
# gentle compression
env=np.abs(v).max(1);k=int(.02*SR);env=np.sqrt(np.convolve(env**2,np.ones(k)/k,"same"))
th=10**(-15/20);v*=np.where(env>th,(np.maximum(env,1e-9)/th)**(-.4),1)[:,None]
subprocess.run(["ffmpeg","-v","error","-y","-i","mus/Feel Good Feel.mp3","-ar",str(SR),"-ac","2","m.wav"])
m,_=sf.read("m.wav");on=np.argmax(np.abs(m).max(1)>.02);m=m[on:on+N].copy()
sp=(env>10**(-38/20)).astype(float)
# duck: hold bridges short gaps, then smooth
h=int(.35*SR);c=np.cumsum(np.r_[np.zeros(h),sp,np.zeros(h)]);hold=(c[2*h:2*h+N]-c[:N]>0).astype(float) if len(c)>=2*h+N else sp
s1=int(.3*SR);hold=np.convolve(np.pad(hold,s1,mode="edge"),np.hanning(s1)/np.hanning(s1).sum(),"same")[s1:-s1][:N]
rm=np.sqrt((m**2).mean());m*=10**(-20/20)/rm
m*=(10**((-14*hold)/20))[:,None]
fo=int(1.0*SR);m[-fo:]*=np.linspace(1,0,fo)[:,None]**1.5
x=np.zeros((N,2))
def put(sig,t,g=1,pan=0):
    p=int(t*SR);q=max(0,-p);p=max(p,0);sig=sig[q:q+N-p]
    x[p:p+len(sig),0]+=sig*g*(1-pan*.5);x[p:p+len(sig),1]+=sig*g*(1+pan*.5)
def whoosh(d=.5):
    n=int(d*SR);z=rng.standard_normal(n);t=np.linspace(0,1,n);o=np.zeros(n)
    for f0,c0 in((400,.3),(1200,.45),(3200,.55)): o+=bp(z,f0*.6,f0*1.7)*np.exp(-((t-c0)/.17)**2)
    o*=np.sin(np.pi*t);return o/np.abs(o).max()
def pop():
    n=int(.12*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(420*t+ 700*(1-np.exp(-t*40))/40*3))*np.exp(-t*38)*np.minimum(1,t*600)
def shimmer():
    n=int(1.6*SR);t=np.arange(n)/SR;o=np.zeros(n)
    for j,f0 in enumerate((1661.2,2076.7,2489,3322.4,4153.3)):   # Ab major, same key as the track
        d=j*.055;q=np.clip(t-d,0,None);o+=np.where(t>=d,np.sin(2*np.pi*f0*q)*np.exp(-q*4.2)*np.minimum(1,q*300),0)*.8**j
    return o/np.abs(o).max()
def hit():
    n=int(.6*SR);t=np.arange(n)/SR;return np.sin(2*np.pi*(52*t+3.2*(1-np.exp(-t*28))))*np.exp(-t*7)
for i,s in enumerate(SEG):
    if s[5]: put(whoosh(),T0[i]-.25,.13)
put(hit(),T0[2]+.0,.16);put(shimmer(),HERO[0],.10);put(hit(),T0[5],.16)
for i,(_,a) in enumerate(PILLS): put(pop(),a,.11,-.4)
put(pop(),FLAV[0],.10);put(pop(),CTA[0],.13);put(shimmer(),CTA[0]+.1,.05)
sf.write("mix.wav",v+m+x,SR,subtype="FLOAT");sf.write("bed.wav",m+x,SR);sf.write("vox.wav",v,SR)
for i in range(len(T0)):
    a=int(T0[i]*SR);b=int((T0[i+1] if i+1<len(T0) else TOTAL)*SR);print(i,*[round(20*np.log10(np.sqrt((q[a:b]**2).mean())+1e-9),1) for q in(v,m,x)])
