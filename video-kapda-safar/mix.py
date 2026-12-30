# music (title, chapters, breathers, end), natural sound under footage, effects + narration -> audio/mix.wav (-16 LUFS)
import json,subprocess,re,librosa,numpy as np,soundfile as sf,story
from scipy.signal import butter,sosfilt
P=json.load(open('plan.json'));SR=48000;L=int(P['total']*SR);T=P['total'];B=np.zeros((L,2));A={int(k):v for k,v in P['st'].items()};M=P['marks'];rng=np.random.default_rng(11)
V,_=sf.read('audio/voice.wav');V=V[:L] if len(V)>=L else np.pad(V,(0,L-len(V)))
db=lambda x:10**(x/20)
rmsdb=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
f=SR//50; e=np.sqrt((V[:L//f*f].reshape(-1,f)**2).mean(1)); vl=20*np.log10(np.sqrt((e[e>e.max()*.1]**2).mean()))
on=(e>e.max()*.03).astype(float); hold=np.convolve(on,np.ones(41),'same')>0; g=np.zeros(len(on)); v=0
for i,h in enumerate(hold): v+=((1 if h else 0)-v)*(.16 if h else .06); g[i]=v
duck=np.interp(np.arange(L),np.arange(len(g))*f+f/2,g)
flt=lambda x,c,k='low',o=2: sosfilt(butter(o,np.array(c)/(SR/2),k,output='sos'),x,axis=0)
def pack(x): return x if x.ndim>1 else np.stack([x,x],1)
def t_(d): return np.arange(int(d*SR))/SR
def machine(d=34):   # motor hum, belt rumble, fast clatter
    t=t_(d); h=sum(np.sin(2*np.pi*50*k*t+k)/k**1.2 for k in(1,2,3,4,6)); n=flt(rng.standard_normal((len(t),2)),(120,1500),'band'); am=(1+.5*np.sin(2*np.pi*7.3*t))[:,None]; x=pack(h)*.20+n*am*.9
    for k in np.arange(0,d-.2,1/7.3): a=int(k*SR); c=flt(rng.standard_normal(int(.05*SR)),(700,4200),'band')*np.exp(-t_(.05)*90); x[a:a+len(c)]+=c[:,None]*rng.uniform(.5,1.1)*[1,.7]
    return x
def loom(d=24):
    w,_=librosa.load('sfx/s2182.mp3',sr=SR); w=w/np.abs(w).max(); x=pack(flt(rng.standard_normal(int(d*SR)),500)*.12).copy()
    for j,k in enumerate(np.arange(.1,d-1,.42)):
        y=librosa.resample(w,orig_sr=SR,target_sr=int(SR*(1.0 if j%2 else .78)*rng.uniform(.97,1.03))); a=int((k+rng.normal(0,.008))*SR); y=y[:len(x)-a]; x[a:a+len(y)]+=y[:,None]*(.9 if j%2 else .7)*([1,.6] if j%2 else [.6,1])
    return x
def boil(d=14):
    t=t_(d); x=pack(flt(rng.standard_normal(len(t)),(1800,7000),'band')*.10)+0
    for k in rng.uniform(0,d-.2,int(d*22)): q=t_(.09); fr=rng.uniform(260,900); y=np.sin(2*np.pi*(fr*q+fr*2.4*q*q))*np.exp(-q*45)*rng.uniform(.1,.6); a=int(k*SR); x[a:a+len(y)]+=y[:,None]*rng.uniform(.4,1,2)
    return x
def fire(d=20):
    x=flt(rng.standard_normal((int(d*SR),2)),(60,600),'band')*.35
    for k in rng.uniform(0,d-.1,int(d*14)): y=rng.standard_normal(int(.02*SR))*np.exp(-t_(.02)*rng.uniform(200,600))*rng.uniform(.2,1.6); a=int(k*SR); x[a:a+len(y)]+=flt(y,900,'high')[:,None]*rng.uniform(.3,1,2)
    return x
def drip(d=16):
    x=pack(flt(rng.standard_normal(int(d*SR)),300)*.03)+0
    for k in np.cumsum(rng.uniform(.35,.8,18)): q=t_(.25); fr=rng.uniform(900,1500); y=np.sin(2*np.pi*(fr*q+fr*1.5*q*q))*np.exp(-q*30); a=int(k*SR); y=y[:max(0,len(x)-a)]; x[a:a+len(y)]+=y[:,None]*rng.uniform(.5,1); a+=int(.13*SR); y=y[:max(0,len(x)-a)]; x[a:a+len(y)]+=y[:,None]*.2
    return x
def train(d=16):
    x=flt(rng.standard_normal((int(d*SR),2)),(50,700),'band')
    for k in np.arange(0,d-.6,1.1):
        for q in(0,.17): y=flt(rng.standard_normal(int(.12*SR)),(90,900),'band')*np.exp(-t_(.12)*35)*5; a=int((k+q)*SR); x[a:a+len(y)]+=y[:,None]
    return x
def notes(d=16):
    x=np.zeros((int(d*SR),2))
    for k in np.arange(0,d-.1,1/13): y=flt(rng.standard_normal(int(.03*SR)),(1500,8000),'band')*np.exp(-t_(.03)*120); a=int(k*SR); x[a:a+len(y)]+=y[:,None]*rng.uniform(.6,1)
    return x
def snip(d=12):
    x=np.zeros((int(d*SR),2))
    for k in np.cumsum(rng.uniform(.6,.95,12)):
        for q,a_ in((0,.5),(.09,1)): n=int(.085*SR); y=flt(rng.standard_normal(n),(2500,9000),'band')*np.sin(np.pi*np.arange(n)/n)**2*a_; a=int((k+q)*SR); y=y[:max(0,len(x)-a)]; x[a:a+len(y)]+=y[:,None]
    return x
def room(d=30): return flt(rng.standard_normal((int(d*SR),2)),(60,420),'band')
SND={}
def snd(n):
    if n not in SND:
        x=globals()[n]() if n in('machine','loom','boil','fire','drip','train','notes','snip','room') else pack(librosa.load(f'sfx/{n}.mp3',sr=SR,mono=False)[0].T); SND[n]=x/ np.sqrt((x**2).mean()); 
    return SND[n]
def put(x,at,env): a=int(max(0,at)*SR); N=min(len(x),L-a); B[a:a+N]+=x[:N]*(env[:N,None] if isinstance(env,np.ndarray) else env)
def edges(N,fi,fo): t=np.arange(N)/SR; return np.clip(t/fi,0,1)*np.clip((N/SR-t)/fo,0,1)
def music(n,a,b,src,over,under,fi=.5,fo=1.8):
    x=pack(librosa.load(f'sfx/{n}.mp3',sr=SR,mono=False,offset=src,duration=b-a+.1)[0].T); N=min(int((b-a)*SR),len(x),L-int(a*SR)); x=x[:N]; x=x*db(vl-rmsdb(x)); a_=int(a*SR); d=duck[a_:a_+N]; put(x,a,db(over+(under-over)*d)*edges(N,fi,fo))
def hit(n,at,lev): x=pack(librosa.load(f'sfx/{n}.mp3',sr=SR,mono=False)[0].T); put(x/np.abs(x).max()*db(lev),at,1.)
E5=lambda i:A[i]+P['A'][str(i)]['dur']
music('mu73',M['title']-.1,A[7]+.5,3.8,-4,-40,.1,1.6)          # title and first chapter
for k,src in zip(range(2,7),(28,44,68,84,98)): music('mu73' if k!=5 else 'mu52',M[f'chap{k}']-.2,M[f'chap{k}']+3.4,src if k!=5 else 16,-5,-45,.15,1.2)
music('mu52',E5(39)-.6,M['chap6']+.2,30,-7,-45,.6,.8)
music('mu52',E5(44)-.3,A[45]+.6,46,-9,-45,.3,.8); music('mu52',M['end']-.4,T,60,-4,-45,.3,2.6)
hit('s2918',M['title']-2.4,-11); hit('s195',.12,-20); hit('s1492',E5(3)+.1,-22)
for k in range(1,7): hit('s2983',M[f'chap{k}']+.1,-17); hit('s1489',M[f'chap{k}']-1.0,-19)
for o in P['ov']: hit('s1492',o['a']-.35,-29); hit('s1939' if '₹' in o['big'] else 's2182',o['a']+.02,-23)
for s in P['shots']:
    q=story.SFX.get(s['v'][1])
    if not q: continue
    n,off,lv=q; x=snd(n); d=s['dur']+.3; o=int(off*SR)%max(1,len(x)-int(d*SR)-1) if len(x)>d*SR+2 else 0; y=x[o:o+int(d*SR)]
    if len(y)<int(d*SR): y=np.tile(y,(int(d*SR)//len(y)+1,1))[:int(d*SR)]
    at=max(0,s['at']-.15); a=int(at*SR); N=min(len(y),L-a); y=y[:N]; k=s['v'][0]=='k'; put(y,at,db(vl+lv-(24 if k else 15)-(13 if not k else 6)*duck[a:a+N])*edges(N,.15,.2))
mix=B+V[:,None]; sf.write('audio/pre.wav',mix*.7,SR,subtype='FLOAT')
def meas(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; o=o[o.rindex('Summary'):]
    return [float(re.search(r+r'\s+(-?[\d.]+)',o)[1]) for r in('I:','Peak:','LRA:')]
gain=-16-meas('audio/pre.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i','audio/pre.wav','-af',f'volume={gain}dB,aresample=192000,alimiter=limit=-1.8dB:attack=4:release=60:level=false,aresample=48000','-c:a','pcm_s24le','audio/mix.wav'],check=True)
    m=meas('audio/mix.wav'); print('LUFS %.1f TP %.1f LRA %.1f'%tuple(m))
    if abs(m[0]+16)<.15: break
    gain+=-16-m[0]
spk=duck>.9; print('voice minus bed while speaking dB',round(rmsdb(V[spk])-rmsdb(B[spk].mean(1)),1),'loudest bed second',round(max(rmsdb(B[i:i+SR][duck[i:i+SR]>.9].mean(1)) for i in range(0,L-SR,SR) if (duck[i:i+SR]>.9).mean()>.9)-vl,1))
w=[(rmsdb(B[i:i+SR][duck[i:i+SR]>.9].mean(1))-vl,i/SR) for i in range(0,L-SR,SR) if (duck[i:i+SR]>.9).mean()>.9]; w.sort(reverse=True); print('loudest bed seconds',[(round(a,1),b) for a,b in w[:6]])
