"""awaaz + is video ka apna naya music (sirf hook, khaali hisson aur montage mein) + SFX -> audio/mix.wav   full/ folder se"""
import json,sys,numpy as np,soundfile as sf,librosa
src=open("../sound.py").read();SR=48000;TL=json.load(open("timeline.json"));L=TL["lines"];DUR=TL["dur"];N=int(DUR*SR);rng=np.random.default_rng(505)
exec(src[src.index("t_=lambda"):src.index("L=TL[")]);exec(src[src.index("def whoosh"):src.index("last=-1")]);exec(src[src.index("def crowd"):src.index("def water")])
v,s0=sf.read("audio/voice.wav");v=librosa.resample(v.astype(np.float32),orig_sr=s0,target_sr=SR);v=np.pad(v,(0,max(0,N-len(v))))[:N]
C={l["id"]:l["cut"] for l in L};E={l["id"]:l["start"]+l["dur"] for l in L};mus=np.zeros(N);fx=np.zeros(N)
# --- naya music: bansuri + tar + halki thaap (kafi/bhoopali)
def bans(m,d):
    t=t_(d);f=hz(m)*(1+.006*np.sin(2*np.pi*5.2*t)*np.minimum(1,t/.35));p=2*np.pi*np.cumsum(f)/SR;br=noise(d,1500,5000)[:len(t)]*.05
    return (np.sin(p)+.32*np.sin(2*p)+.1*np.sin(3*p)+br)*np.minimum(1,t/.07)*np.minimum(1,(d-t)/.12)
def tar(m,d=1.1):t=t_(d);f=hz(m);return sum(np.sin(2*np.pi*f*k*t)*np.exp(-t*(3+k*1.8))/k for k in range(1,6))*np.minimum(1,t/.002)*.5
def shk():t=t_(.05);return noise(.05,5000,12000)[:len(t)]*np.exp(-t*70)
def pad(ms,d):t=t_(d);return sum(np.sin(2*np.pi*hz(m)*x*t+rng.random()*6)*g for m in ms for x,g in((1,1),(2.003,.25),(.998,.6)))*np.minimum(1,t/.8)*np.minimum(1,(d-t)/.8)/len(ms)
SC={"kh":[0,2,4,7,9,12,14,16],"ud":[0,2,3,5,7,8,10,12]}
MEL=[[4,None,3,4,5,None,4,None,3,None,2,None,1,2,3,None],[2,None,3,2,1,None,0,None,1,None,2,3,4,None,None,None],[5,None,4,5,6,None,5,None,4,None,3,None,2,3,4,None],[3,None,2,1,2,None,1,None,0,None,None,None,None,None,None,None]]
def naya(d,root,bpm,mood="kh",drum=1):
    q=60/bpm/2;b=np.zeros(int((d+2)*SR));sc=SC[mood];ch=[[0,4,7],[-3,0,4],[5,9,12],[7,11,14]] if mood=="kh" else [[0,3,7],[-4,0,3],[-2,2,5],[0,3,7]];i=0
    while i*q<d:
        bar=i//8;k=i%8;c=ch[bar%4];n=MEL[(i//16)%4][i%16]
        if k==0:add(b,pad([root+x for x in c],min(8*q+.8,d-i*q+.8)),i*q,.16)
        add(b,tar(root+12+c[[0,2,1,2,0,2,1,2][k]]),i*q+(.012 if k%2 else 0),.20 if drum else .13)
        if n is not None:add(b,bans(root+24+sc[n],q*(1.9 if k%4==0 else 1.2)),i*q,.10)
        if drum:
            if k in(0,3,6):add(b,ge(),i*q,.45)
            if k in(2,6):add(b,na(),i*q,.12)
            add(b,shk(),i*q,.05)
        i+=1
    return fade(b[:int(d*SR)],.5,1.1)
def bed(a,z,g,root=50,bpm=96,mood="kh",drum=1):x=naya(z-a,root,bpm,mood,drum);add(mus,x/np.sqrt(np.mean(x**2))*g,a)
bed(0,C[4]+.6,.036,50,88,"ud")                      # hook
bed(E[5]-.1,C[6]+.4,.030,52,112);bed(E[6]-.2,C[7]+.9,.030,52,104)
bed(E[101]-.3,E[17]+.5,.034,50,104)                  # mandi ki subah
bed(E[23]-.1,C[25]+.4,.034,53,112)                  # thela
bed(E[105]-.3,E[30]+.3,.030,45,66,"ud",0)            # 20 din baad
bed(E[34]-.1,E[35]+.4,.028,45,60,"ud",0);bed(E[37]-.1,C[38]+.6,.026,45,60,"ud",0)
bed(E[106]-.1,E[40]+.3,.030,48,76,"ud",0)
bed(E[49]-.1,E[50]+.4,.034,50,100)
bed(E[61]-.2,E[62]+.2,.032,52,108);bed(C[69]-.4,C[70]+.2,.038,53,116)
bed(E[74]-.1,E[113]+.4,.034,48,112,"ud");bed(C[78]-.6,C[79]+.5,.034,45,64,"ud",0)            # lifafa khulna
bed(C[80]-.3,E[82]+1.3,.026,46,62,"ud",0)           # chitthi
bed(E[84]-.1,E[86]+.5,.040,53,118);bed(E[88]-.2,E[89]+.4,.036,50,92)
bed(E[91]-.1,C[116]+.4,.036,50,100);bed(E[115]-.1,C[92]+.7,.040,50,100);bed(E[97]-.4,DUR,.040,50,100)
e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));mus*=1/(1+np.clip(e/.05,0,1)*1.1)
# --- SFX
def rust():t=t_(.38);return noise(.38,1800,8000)[:len(t)]*np.abs(np.sin(2*np.pi*8*t))**2*np.exp(-t*3)
def penc():x=noise(.5,1500,6000);return x*np.sin(np.pi*np.arange(len(x))/len(x))**2
def ring():
    b=np.zeros(int(.8*SR))
    for j in range(6):
        t=t_(.09);add(b,(np.sin(2*np.pi*[1046,1318][j%2]*t)+.4*np.sin(2*np.pi*[2093,2637][j%2]*t))*np.minimum(1,t/.004)*np.minimum(1,(.09-t)/.02),j*.1)
    return b
def dil():b=np.zeros(SR);t=t_(.3);k=np.sin(2*np.pi*(62*t-30*t**2))*np.exp(-t*14);add(b,k,0);add(b,k,.24,.7);return b
def jadu():
    b=np.zeros(3*SR)
    for j,m in enumerate((74,78,81,86,90,93)):add(b,tar(m,2.2),j*.07,.6)
    return b
K_={"thud":(thud,.36),"cash":(cashx,.11),"rust":(rust,.16),"pencil":(penc,.07),"ring":(ring,.10),"dil":(dil,.24),"jadu":(jadu,.16)};last=-1
for t,k in sorted(e for f in sys.argv[1:] for e in json.load(open(f))):
    if k=="pop":
        if t-last<.09:continue
        last=t;add(fx,popx(.9+rng.random()*.35),t,.075)
    elif k in K_:add(fx,K_[k][0](),t,K_[k][1])
for i,l in enumerate(L):
    if i:add(fx,whoosh(.45 if l["sec"] else .26),l["cut"]-.13,.09 if l["sec"] else .025)
def amb(a,z,g,f=crowd):x=f(z-a);x*=g/np.sqrt(np.mean(x**2)+1e-9);add(fx,x,a)
def jhingur(d):t=np.arange(int(d*SR))/SR;return np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*17*t)>0)*(np.sin(2*np.pi*.8*t)>-.2)*np.minimum(1,t/.4)*np.minimum(1,(d-t)/.4)
for a,z,g in((4,7,.018),(17,24,.022),(24,30,.020),(110,67,.015),(32,33,.012),(50,57,.017),(59,61,.020),(63,66,.017),(67,69,.017),(85,86,.032),(87,89,.014)):amb(C[a],C[z],g)
amb(C[35],C[38],.0045,jhingur)
h,s1=sf.read("../audio/laugh.wav");h=librosa.resample(h.astype(np.float32),orig_sr=s1,target_sr=SR);h=librosa.effects.trim(h,top_db=30)[0];h*=.09/np.sqrt(np.mean(h**2))
for n,P in((5,((0,.02,.7),(4.5,.12,.42),(-2,.22,.45))),(32,((0,.02,.6),))):
    for st,dl,g in P:x=librosa.effects.pitch_shift(h,sr=SR,n_steps=st)[:int(1.6*SR)];x=x*np.minimum(1,(len(x)-np.arange(len(x)))/SR/.5);add(fx,x,E[n]+dl,g)
f=np.minimum(1,(N-np.arange(N))/SR/.5);mk=lambda g:np.concatenate([np.zeros(g),mus[:-g]])
sf.write("audio/mix.wav",(np.stack([v+fx+mus*.85+mk(530)*.35,v+fx+mus*.85+mk(790)*.35],1)*f[:,None]).astype(np.float32),SR,subtype="FLOAT");print("ok",N/SR,"music sec",round(float((np.abs(mus)>1e-4).mean()*DUR)))
