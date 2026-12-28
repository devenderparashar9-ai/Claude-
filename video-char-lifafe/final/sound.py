"""awaaz + naya music (sirf intro, hansi aur aakhri suspense) + SFX -> audio/mix.wav   (final/ folder se chalayein)"""
import json,sys,numpy as np,soundfile as sf,librosa
src=open("../sound.py").read();SR=48000;TL=json.load(open("timeline.json"));L=TL["lines"];DUR=TL["dur"];N=int(DUR*SR);rng=np.random.default_rng(77)
exec(src[src.index("t_=lambda"):src.index("L=TL[")]);exec(src[src.index("def whoosh"):src.index("last=-1")]);exec(src[src.index("def crowd"):src.index("def water")])
v,s0=sf.read("audio/voice.wav");v=librosa.resample(v.astype(np.float32),orig_sr=s0,target_sr=SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
C=[l["cut"] for l in L]+[DUR];E=[l["start"]+l["dur"] for l in L];mus=np.zeros(N)
def bed(a,z,g,**k):x=groove(z-a,**k);add(mus,x/np.sqrt(np.mean(x**2))*g,a)
bed(0,C[1]+.3,.036,root=52,bpm=112);bed(E[2]-.1,C[3]+.9,.034,root=52,bpm=112);bed(E[4]-.9,DUR,.034,root=44,bpm=70,drum=0)
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));mus*=1/(1+np.clip(e/.05,0,1)*.9);fx=np.zeros(N);last=-1
def rust():t=t_(.38);return noise(.38,1800,8000)[:len(t)]*np.abs(np.sin(2*np.pi*8*t))**2*np.exp(-t*3)
for t,k in sorted(e for f in sys.argv[1:] for e in json.load(open(f))):
    if k=="pop":
        if t-last<.09:continue
        last=t;add(fx,popx(.9+rng.random()*.35),t,.085)
    elif k!="_":add(fx,{"thud":thud,"cash":cashx,"rust":rust}[k](),t,{"thud":.4,"cash":.12,"rust":.16}[k])
for t in C[1:-1]+[L[0]["start"]*0+L[0]["dur"]*.4+C[0],C[1]+L[1]["dur"]*.46]:add(fx,whoosh(.32),t-.14,.06)
b=crowd(C[3]);b*=.022/np.sqrt(np.mean(b**2)+1e-9);add(fx,b,0)
for i in range(6):t=t_(.05);add(fx,noise(.05,150,1200)[:len(t)]*np.exp(-t*70),.12+i*.393,.10)
h,s1=sf.read("../audio/laugh.wav");h=librosa.resample(h.astype(np.float32),orig_sr=s1,target_sr=SR);h=librosa.effects.trim(h,top_db=30)[0];h*=.09/np.sqrt(np.mean(h**2))
for st,dl,g in((0,.02,.7),(4.5,.12,.42),(-2,.22,.45)):x=librosa.effects.pitch_shift(h,sr=SR,n_steps=st)[:int(1.7*SR)];x=x*np.minimum(1,(len(x)-np.arange(len(x)))/SR/.5);add(fx,x,E[1]+dl,g)
f=np.minimum(1,(N-np.arange(N))/SR/.4);mk=lambda g:np.concatenate([np.zeros(g),mus[:-g]])
sf.write("audio/mix.wav",(np.stack([v+fx+mus*.85+mk(530)*.35,v+fx+mus*.85+mk(790)*.35],1)*f[:,None]).astype(np.float32),SR,subtype="FLOAT");print("ok",N/SR)
