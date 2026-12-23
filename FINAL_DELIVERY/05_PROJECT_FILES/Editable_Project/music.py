import numpy as np, soundfile as sf
from scipy.signal import butter,sosfilt,fftconvolve
SR=48000; rng=np.random.default_rng(7)
N={n:i for i,n in enumerate(['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'])}
def f(n): return 440*2**((N[n[:-1]]+12*(int(n[-1])+1)-69)/12)
def lp(x,c,o=2): return sosfilt(butter(o,c/(SR/2),output='sos'),x,axis=0)
def hp(x,c,o=2): return sosfilt(butter(o,c/(SR/2),'high',output='sos'),x,axis=0)
def T(d): return np.arange(int(d*SR))/SR
def ir(d=2.6):
    t=T(d); x=rng.standard_normal((len(t),2))*np.exp(-t*2.6)[:,None]; x[:int(.012*SR)]=0
    x=hp(lp(x,4200),220); return x/np.sqrt((x**2).sum(0))
IR=ir()
def verb(x,w=.35):
    y=np.stack([fftconvolve(x[:,c],IR[:,c])[:len(x)] for c in (0,1)],1); return x*(1-w*.4)+y*w
class Mix:
    def __init__(s,d): s.b=np.zeros((int(d*SR)+SR*4,2))
    def add(s,x,at,g=1,pan=0):
        if x.ndim==1: x=np.stack([x*np.cos((pan+1)*np.pi/4),x*np.sin((pan+1)*np.pi/4)],1)*1.2
        a=max(0,int(at*SR)); e=min(len(s.b),a+len(x)); s.b[a:e]+=x[:e-a]*g
def pad(chord,d,cut=900):
    t=T(d); o=np.zeros((len(t),2))
    for n in chord:
        for c in (0,1):
            for k in range(3):
                fr=f(n)*2**(rng.uniform(-7,7)/1200); ph=rng.uniform(0,6.28)
                for h in range(1,7): o[:,c]+=np.sin(2*np.pi*fr*h*t+ph*h)/h**1.7/len(chord)/3
    env=np.minimum(1,t/1.4)*np.minimum(1,(d-t)/1.4); return lp(o,cut)*env[:,None]
def keys(n,d=2.4,b=1.0):
    t=T(d); fr=f(n); m=np.sin(2*np.pi*fr*2*t)*np.exp(-t*5)*1.1*b
    x=np.sin(2*np.pi*fr*t+m)*np.exp(-t*2.1)+.25*np.sin(2*np.pi*fr*3.01*t)*np.exp(-t*7)*b
    return x*np.minimum(1,t/.004)*np.minimum(1,(d-t)/.2)
def bass(n,d):
    t=T(d); fr=f(n); return (np.sin(2*np.pi*fr*t)+.3*np.sin(4*np.pi*fr*t))*np.minimum(1,t/.02)*np.minimum(1,(d-t)/.15)
def thump(d=.35):
    t=T(d); return np.sin(2*np.pi*(48*t+9*(1-np.exp(-t*28))/1))*np.exp(-t*12)
def shaker(d=.06):
    t=T(d); return hp(rng.standard_normal(len(t)),6000)*np.exp(-t*70)
def tick(d=.05,fr=2300):
    t=T(d); return (np.sin(2*np.pi*fr*t)+.5*np.sin(2*np.pi*fr*1.63*t))*np.exp(-t*160)
def fin(m,d,name,pk=.7,fade=3,w=.35):
    x=verb(m.b,w)[:int(d*SR)]; x=hp(x,38); n=int(fade*SR); x[-n:]*=np.linspace(1,0,n)[:,None]**1.5; x*=pk/np.abs(x).max(); sf.write(f'audio/{name}.wav',x,SR,subtype='PCM_24')
def song(name,d,bpm,prog,pat,cut=900,drums=0,bassg=.35,padg=.5,keyg=.3,bars=1,swell=None,pk=.7):
    b=60/bpm; bar=4*b; m=Mix(d); i=0
    while i*bar*bars<d:
        ch,root=prog[i%len(prog)]; t0=i*bar*bars; L=min(bar*bars+1.2,d+3.5-t0); lv=1 if swell is None else np.interp(t0/d,*swell)
        m.add(pad(ch,L,cut),t0,padg*(.7+.3*lv))
        for r in range(bars):
            m.add(bass(root,bar*.95),t0+r*bar,bassg*lv)
            for s,k in pat:
                if rng.random()<.96: m.add(keys(ch[k%len(ch)][:-1]+str(int(ch[k%len(ch)][-1])+1+k//len(ch)),2.2,rng.uniform(.5,1)),t0+r*bar+s*b+rng.normal(0,.004),keyg*rng.uniform(.75,1)*lv,rng.uniform(-.5,.5))
            if drums and lv>.5:
                for s in (0,2): m.add(thump(),t0+r*bar+s*b,.35*drums*lv)
                for s in np.arange(.5,4,1): m.add(shaker(),t0+r*bar+s*b,.05*drums*lv,.3)
        i+=1
    fin(m,d,name,pk)
if __name__=='__main__':
    import os; os.makedirs('audio',exist_ok=True)
    song('m_hook',90,84,[(['D3','A3','D4','F4'],'D2'),(['A#2','F3','A#3','D4'],'A#1'),(['G2','D3','G3','A#3'],'G1'),(['A2','E3','A3','C#4'],'A1')],[(0,0),(.75,1),(1.5,2),(2.25,3),(3,2),(3.5,1)],800,drums=1,swell=([0,.12,.5,1],[.45,.8,1,1]))
    song('m_corp',130,92,[(['A2','E3','A3','C4'],'A1'),(['F2','C3','F3','A3'],'F1'),(['C3','G3','C4','E4'],'C2'),(['G2','D3','G3','B3'],'G1')],[(0,0),(1,2),(1.5,3),(2.5,1),(3.5,2)],700,drums=.6,swell=([0,.1,1],[.6,.9,.9]))
    song('m_end',110,80,[(['D3','A3','D4','F#4'],'D2'),(['G2','D3','G3','B3'],'G1'),(['B2','F#3','B3','D4'],'B1'),(['A2','E3','A3','C#4'],'A1')],[(0,0),(.5,1),(1,2),(1.5,3),(2,4),(2.5,3),(3,2),(3.5,1)],1100,drums=.7,swell=([0,.3,.75,1],[.5,.7,1,1]))
    d=100; m=Mix(d)   # tension
    for i in range(0,int(d/8)+1): m.add(pad([['D2','A2','D3'],['D2','A#2','D3'],['C#2','A2','E3'],['D2','G2','D3']][i%4],10,420),i*8,.8)
    for i in range(int(d/1.5)): m.add(thump(.4),i*1.5,.3); m.add(thump(.4),i*1.5+.28,.16)
    fin(m,d,'m_tense',.6)
    prog=[['D3','A3','F4'],['F3','C4','A4'],['G3','D4','A#4'],['A3','E4','C#5'],['D3','A3','F4'],['A#2','F3','D4'],['C3','G3','E4']]
    for k,c in enumerate(prog):
        m=Mix(6); m.add(pad(c[:2],5,900),0,.5)
        for j,n in enumerate(c): m.add(keys(n,3.5,.8),.12+j*.14,.45,[-.4,0,.4][j]); 
        m.add(thump(.5),.12,.4); fin(m,6,f's_card{k+1}',.6,2.5,.45)
    m=Mix(5); m.add(thump(.9),0,1); m.add(pad(['D2','A2'],4,300),0,.8); fin(m,5,'x_hit',.7,2,.5)
    m=Mix(1.2); t=T(1.1); n=lp(rng.standard_normal(len(t)),1800)*np.sin(np.pi*t/1.1)**3; m.add(hp(n,250),0,1); fin(m,1.2,'x_whoosh',.5,.3,.2)
    m=Mix(.4); m.add(tick(),0,1); fin(m,.4,'x_tick',.5,.1,.08)
    m=Mix(1.6); [m.add(keys(x,1.4,1.2),j*.07,.5) for j,x in enumerate(('A5','D6'))]; fin(m,1.6,'x_ding',.45,.6,.25)
    m=Mix(.5); t=T(.12); m.add(np.sin(2*np.pi*180*t)*np.exp(-t*40)+.3*lp(rng.standard_normal(len(t)),900)*np.exp(-t*60),0,1); fin(m,.5,'x_tap',.5,.2,.1)
    # warehouse room tone
    d=60; t=T(d); x=np.stack([lp(rng.standard_normal(len(t)),380) for _ in (0,1)],1); m=Mix(d); m.add(x,0,1)
    for a in np.cumsum(rng.uniform(3,8,10)):
        tt=T(.5); c=sum(np.sin(2*np.pi*fr*tt)*np.exp(-tt*rng.uniform(9,20)) for fr in rng.uniform(300,1900,5)); m.add(lp(c,1500),a,.12,rng.uniform(-.8,.8))
    fin(m,d,'a_room',.4,3,.6)
