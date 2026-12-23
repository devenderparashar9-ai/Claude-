# music, effects, natural sound + narration -> audio/mix.wav (-16 LUFS)
import json,subprocess,re,os,numpy as np,soundfile as sf
P=json.load(open('plan.json'));SR=48000;L=int(P['total']*SR);T=P['total'];B=np.zeros((L,2));A={int(k):v for k,v in P['st'].items()};M=P['marks']
V,_=sf.read('audio/voice.wav');V=V[:L] if len(V)>=L else np.pad(V,(0,L-len(V)))
db=lambda x:10**(x/20)
def rmsdb(x): return 20*np.log10(np.sqrt((x**2).mean())+1e-9)
f=SR//50; e=np.sqrt((V[:L//f*f].reshape(-1,f)**2).mean(1)); vl=20*np.log10(np.sqrt((e[e>e.max()*.1]**2).mean()))
on=(e>e.max()*.03).astype(float); hold=np.convolve(on,np.ones(35),'same')>0; g=np.zeros(len(on)); v=0
for i,h in enumerate(hold): v+=( (1 if h else 0)-v)*(.12 if h else .045); g[i]=v
duck=np.interp(np.arange(L),np.arange(len(g))*f+f/2,g)   # 1 while speaking
def load(n):
    x,_=sf.read(f'audio/{n}.wav'); return x if x.ndim>1 else np.stack([x,x],1)
def music(n,a,b,over,under,fi=1.,fo=2.5):   # level relative to voice, dB, in gaps / under speech
    x=load(n); a_=int(max(0,a)*SR); N=min(int((b-a)*SR),L-a_,len(x)); x=x[:N]*db(vl-rmsdb(x)); d=duck[a_:a_+N]; env=db(over+(under-over)*d)
    t=np.arange(N)/SR; env=env*np.clip(t/fi,0,1)*np.clip((N/SR-t)/fo,0,1); B[a_:a_+N]+=x*env[:,None]
def fx(n,at,lev):
    x=load(n); x=x/np.abs(x).max()*db(lev); a=int(max(0,at)*SR); N=min(len(x),L-a); 
    if N>0: B[a:a+N]+=x[:N]
music('m_hook',0,min(90,M['title']+4.3),-5,-21,.6,2)
for k in range(1,8):
    x=load(f's_card{k}'); a=int((M[f'chap{k}'])*SR); x=x*db(vl-4-rmsdb(x[:SR*3])); N=min(len(x),L-a); B[a:a+N]+=x[:N]*db(-14*duck[a:a+N])[:,None]
E5=lambda i:A[i]+P['A'][str(i)]['dur']
music('m_tense',A[35]-.5,min(A[35]+99,E5(40)+.8),-10,-22,2,3)
music('m_corp',M['chap7']+2.2,min(M['chap7']+130,E5(56)+1.2),-12,-24,3,3)
music('m_end',A[63]-1,T,-6,-21,2,3.5)
# effects
fx('x_hit',M['title']+.3,-13); 
for s in P['shots']:
    if s['v'][0]!='g': continue
    n=s['v'][1];t0=s['at'];p=s['P']; ks={k:v for k,v in p.items() if isinstance(v,(int,float))}
    fx('x_whoosh',t0-.45,-31)
    if n=='g2': [fx('x_tap',t0+p[k],-28) for k in('a','b')]; [fx('x_ding',t0+p[k]+.5,-26) for k in('a3','b3')]
    elif n=='g3': fx('x_tap',t0+p['a'],-28);fx('x_tap',t0+p['b'],-28);[fx('x_tick',t0+p['c']-.3+j*.13,-36) for j in range(11)];fx('x_ding',t0+p['c']+1.2,-25)
    elif n=='days': [fx('x_hit',t0+p[k],-24) for k in 'abc']
    elif n=='udhaar': fx('x_hit',t0+.05,-12)
    elif n=='rot': [fx('x_tick',t0+p['b']+.42*(j+1),-28) for j in range(4)]
    elif n not in('title','chap','end'): [fx('x_tap',t0+v,-29) for v in ks.values()]
for o in P['ov']: fx('x_tap',o['a'],-30)
# natural sound that belongs to the clip itself
NAT={12544665,16177622,18378361,5857006,8177563,5562568,10628544,5837413,852388,4727768,5149779,5259952,5371527,5675641,992601,4473250}
import shot
for s in P['shots']:
    if s['v'][0]=='c' and s['v'][1] in NAT:
        _,i,at=s['v']; fps,d=shot.probe(i); step=2 if fps>40 else 1; at=max(0,min(at,d-s['dur']-.1)); 
        r=subprocess.run(['ffmpeg','-v','error','-ss',str(at),'-t',str(s['dur']+.4),'-i',f'../clips/{i}.mp4','-vn','-ac','2','-ar','48000','-af','highpass=f=90,lowpass=f=9000','-f','f32le','-'],capture_output=True).stdout
        x=np.frombuffer(r,'float32').reshape(-1,2).astype(float); 
        if len(x)<SR: continue
        x=np.clip(x,-4*np.sqrt((x**2).mean()),4*np.sqrt((x**2).mean())); x=x*db(vl-rmsdb(x)); a=int(max(0,s['at']-.2)*SR); N=min(len(x),L-a); x=x[:N]; q=int(.35*SR); x[:q]*=np.linspace(0,1,q)[:,None]; x[-q:]*=np.linspace(1,0,q)[:,None]; B[a:a+N]+=x*db(-16-11*duck[a:a+N])[:,None]
r=load('a_room'); r=np.concatenate([r]*(L//len(r)+1))[:L]; B+=r*db(vl-34-rmsdb(r))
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
