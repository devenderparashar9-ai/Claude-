# music only where nobody speaks (title, chapters, two pauses, end), market sound under footage, effects + narration -> audio/mix.wav (-16 LUFS)
import json,subprocess,re,librosa,numpy as np,soundfile as sf
from scipy.signal import butter,sosfilt
P=json.load(open('plan.json'));SR=48000;L=int(P['total']*SR);T=P['total'];B=np.zeros((L,2));A={int(k):v for k,v in P['st'].items()};M=P['marks'];rng=np.random.default_rng(5)
SRC=[0,16,32,48,64,80,96,112,20,40]   # start second inside each track: title, chapters 2-7, end, two quiet moments
V,_=sf.read('audio/voice.wav');V=V[:L] if len(V)>=L else np.pad(V,(0,L-len(V)))
db=lambda x:10**(x/20)
rmsdb=lambda x:20*np.log10(np.sqrt((x**2).mean())+1e-9)
f=SR//50; e=np.sqrt((V[:L//f*f].reshape(-1,f)**2).mean(1)); vl=20*np.log10(np.sqrt((e[e>e.max()*.1]**2).mean()))
on=(e>e.max()*.03).astype(float); hold=np.convolve(on,np.ones(41),'same')>0; g=np.zeros(len(on)); v=0
for i,h in enumerate(hold): v+=((1 if h else 0)-v)*(.16 if h else .06); g[i]=v
duck=np.interp(np.arange(L),np.arange(len(g))*f+f/2,g)   # 1 while speaking
pack=lambda x: x if x.ndim>1 else np.stack([x,x],1)
flt=lambda x,c,k='low',o=2: sosfilt(butter(o,np.array(c)/(SR/2),k,output='sos'),x,axis=0)
def edges(N,fi,fo): t=np.arange(N)/SR; return np.clip(t/fi,0,1)*np.clip((N/SR-t)/fo,0,1)
def put(x,at,env=1.): a=int(max(0,at)*SR); N=min(len(x),L-a); B[a:a+N]+=x[:N]*(env[:N,None] if isinstance(env,np.ndarray) else env)
def music(n,a,b,src,over,fi=.15,fo=1.2):
    x=pack(librosa.load(f'sfx/{n}.mp3',sr=SR,mono=False,offset=src,duration=b-a+.1)[0].T); N=min(int((b-a)*SR),len(x),L-int(a*SR)); x=x[:N]; x=x*db(vl-rmsdb(x)); a_=int(a*SR); put(x,a,db(over-45*duck[a_:a_+N])*edges(N,fi,fo))
SFXC={}
def hit(n,at,lev):
    if n not in SFXC: x=pack(sf.read(f'sfx/{n}.wav')[0]) ; SFXC[n]=x/np.abs(x).max()
    put(SFXC[n],at,db(lev))
E5=lambda i:A[i]+P['A'][str(i)]['dur']
music('Jalandhar',M['title']-.1,M['chap1']+2.6,SRC[0],-4,.1,1.4)
for k in range(2,7): music('Jalandhar',M[f'chap{k}']-.2,M[f'chap{k}']+2.7,SRC[k-1],-5)
music('Long_Note_Two',E5(4)-.2,A[5]+.4,SRC[8],-9,.3,.6); music('Long_Note_Two',E5(35)-.2,M['chap5'],SRC[9],-8,.3,.5)
music('Jalandhar',M['end']-.3,T,SRC[7],-4,.3,2.4)
hit('s2918',M['title']-2.4,-13); hit('s195',.12,-20)
for k in range(1,7): hit('s2983',M[f'chap{k}']+.1,-17); hit('s1489',M[f'chap{k}']-1.0,-20)
for o in P['ov']: hit('s1492',o['a']-.35,-29); hit('s1939' if '₹' in o['big'] else 's2182',o['a']+.02,-23)
def tick(at,lev): q=np.arange(int(.03*SR))/SR; put(pack(np.sin(2*np.pi*2300*q)*np.exp(-q*180)*db(lev)),at)
for s in P['shots']:
    if s['v'][0]!='g': continue
    n=s['v'][1]; t0=s['at']; c={k:v for k,v in s['P'].items() if isinstance(v,(int,float)) and k in 'abcdetvq'}
    if n in('title','end'): continue
    if n=='chap': continue
    if n=='XX': [tick(t0+.2+j*.11,-24) for j in range(int((s['dur']-1.2)/.11))]; hit('s2182',t0+s['dur']-1.1,-22); continue
    hit('s1492',t0-.35,-30)
    for k,x in c.items():
        if (n,k) in(('calc','c'),('dream','d'),('bill','t'),('bill','g'),('net','a')): hit('s1939',t0+x,-20)
        else: hit('s2182',t0+x,-25)
def cl(at,lev,f0,f1,dec,d=.35): t=np.arange(int(d*SR))/SR; x=flt(rng.standard_normal(len(t)),(f0,f1),'band')*np.exp(-t*dec); put(pack(x/np.abs(x).max()*db(lev)),at)
def ping(at,lev,f=420,dec=9): t=np.arange(int(.6*SR))/SR; x=sum(np.sin(2*np.pi*f*r*t)*np.exp(-t*dec*r**.5)/r for r in(1,2.76,5.4,8.9)); put(pack(x/np.abs(x).max()*db(lev)),at)
def ev(s,clip_t,fn):
    at=s['v'][2]; x=clip_t-at
    if 0<=x<s['dur']-.05: fn(s['at']+x)
for s in P['shots']:
    if s['v'][0]!='c': continue
    i=s['v'][1]
    if i=='khuli':
        for x in(.55,.85,1.10,1.35): ev(s,x,lambda a:(ping(a,-15,900,14),cl(a,-15,1500,9000,45)))
        for x in np.arange(1.7,3.4,.16): ev(s,x,lambda a:cl(a,-25,180,1800,16))
    if i=='khuli_r':
        for x in np.arange(1.2,3.2,.2): ev(s,x,lambda a:cl(a,-25,180,1800,16))
        for x in(3.8,4.1,4.35,4.6): ev(s,x,lambda a:ping(a,-19,620,16))
    if i=='taar_tight':
        for x in(1.9,3.3,4.7): ev(s,x,lambda a:ping(a,-19,520,10))
    if i=='taar_loose': ev(s,2.1,lambda a:cl(a,-22,800,5000,9,.5))
    if i.startswith('press'):
        for x in(1.0,3.4): ev(s,x,lambda a:cl(a,-17 if 'tight' in i else -21,70,500 if 'loose' in i else 900,14))
    if i=='mac_hole': ev(s,s['v'][2]+.15,lambda a:cl(a,-22,900,6000,9,.4))
# market sound: the clip's own when it has it, else the crowd recorded in the other market clips
def nat(i): 
    r=subprocess.run(['ffmpeg','-v','error','-i',f'clips/{i}.mp4','-vn','-ac','2','-ar','48000','-af','highpass=f=110,lowpass=f=6500','-f','f32le','-'],capture_output=True).stdout
    x=np.frombuffer(r,'float32').reshape(-1,2).astype(float); r_=np.sqrt((x**2).mean()); return np.clip(x,-3.5*r_,3.5*r_)/r_
OWN={i:nat(i) for i in('6690776','20031164')}; CROWD={'36899602','31485217','29614662','29614664','12544665','40443731','35183812','8177447','3825924','a338932646','a426659060','36857853','8177624','a466135408','39913311','m4147'}
def rain(d): x=flt(rng.standard_normal((int(d*SR),2)),(500,7000),'band'); return x/np.sqrt((x**2).mean())
SEA={'m34288','m35347','m35454','10452020','m30979','m4011'}; ROOM={'hero','godown','grade','khuli','khuli_r','press_tight','press_loose'}
def sea(d): x=flt(rng.standard_normal((int(d*SR),2)),(120,1400),'band'); t=np.arange(len(x))/SR; x=x*(1+.5*np.sin(2*np.pi*.17*t+1))[:,None]; return x/np.sqrt((x**2).mean())
def room(d): x=flt(rng.standard_normal((int(d*SR),2)),(50,420),'band'); return x/np.sqrt((x**2).mean())
def night(d): x=flt(rng.standard_normal((int(d*SR),2)),(60,350),'band'); t=np.arange(len(x))/SR; x=x/np.sqrt((x**2).mean())+(.25*np.sin(2*np.pi*4300*t)*(np.sin(2*np.pi*14*t)>0)*(np.sin(2*np.pi*.8*t)>0))[:,None]; return x
for j,s in enumerate(P['shots']):
    if s['v'][0]!='c': continue
    i,at=s['v'][1:3]; d=s['dur']+.4; n=int(d*SR); lv=-17
    if i in OWN: x=OWN[i]; o=int(at*SR)
    elif i in CROWD: x=OWN['6690776']; o=int((j*3.7)%20*SR)
    elif i in SEA: x=sea(d); o=0; lv=-15
    elif i in ROOM: x=room(d); o=0; lv=-24
    elif i in('30275280',): x=night(d); o=0; lv=-19
    else: continue
    y=x[o:o+n]; y=np.concatenate([y,x[:n-len(y)]]) if len(y)<n else y; a=int(max(0,s['at']-.2)*SR); N=min(len(y),L-a); put(y[:N],a/SR,db(vl+lv-12*duck[a:a+N])*edges(N,.2,.2))
mix=B+V[:,None]; sf.write('audio/pre.wav',mix*.7,SR,subtype='FLOAT')
def meas(p):
    o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; o=o[o.rindex('Summary'):]
    return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1]),float(re.search(r'LRA:\s+(-?[\d.]+)',o)[1])
gain=-16-meas('audio/pre.wav')[0]
for _ in range(3):
    subprocess.run(['ffmpeg','-v','error','-y','-i','audio/pre.wav','-af',f'volume={gain}dB,aresample=192000,alimiter=limit=-1.8dB:attack=4:release=60:level=false,aresample=48000','-c:a','pcm_s24le','audio/mix.wav'],check=True)
    m=meas('audio/mix.wav'); print('LUFS %.1f TP %.1f LRA %.1f'%m); 
    if abs(m[0]+16)<.15: break
    gain+=-16-m[0]
spk=duck>.9; print('voice minus bed while speaking dB',round(rmsdb(V[spk])-rmsdb(B[spk].mean(1)),1))
