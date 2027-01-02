# 9:16 reel: pa/ word times -> shots, captions, sound -> reel.mp4.  python3 reel.py plan|shots|ass|mix|final
import json,os,re,subprocess,sys,glob,numpy as np
from parse2 import segs
S={s['i']:s for s in segs()}; A={i:json.load(open(f'pa/{i:03d}.json')) for i in S}; GAP={1:.10,2:.10,3:.22,4:.12,5:.34,6:.30,7:.16,8:.34,9:.14,10:.42,11:.14}
at={};t=.35
for i in S: at[i]=t; t+=A[i]['dur']+GAP.get(i,0)
END=t; T=round(round((END+1.3)*25)/25,2); fr=lambda x:round(round(x*25)/25,2)
def cue(i,w=None):
    if not w: return at[i]
    for k,(d,_) in enumerate(S[i]['toks'] and [(x[0],0) for x in S[i]['toks']]):
        if d.startswith(w): return at[i]+A[i]['tok'][k][0]
    raise SystemExit(f'no cue {i} {w}')
# line, word, clip, start second   (v: vertical 3D in c3/, s: 4K stock cropped to 9:16)
SH=[(1,None,'v','hero',0),(2,None,'s','15534764',1),(2,'तार','v','khuli',.8),(3,'50','v','mac_hole',.1),(3,'दाग़ी','v','mac_stain',.1),(4,None,'v','godown',0),(4,'कोई','v','khuli',1.5),(5,None,'v','mac_tag',.1),(5,'कचरा','v','khuli_r',.9),(5,'और','v','hero',2.6),(6,None,'s','29614662',1),
 (7,None,'v','taar_tight',.2),(7,'असली','v','taar_tight',1.6),(8,None,'v','taar_loose',.45),(9,None,'v','press_tight',0),(9,'असली','v','press_tight',.9),(10,None,'v','press_loose',.1),(11,None,'v','hero',.4),(11,'तो','v','godown',0),(12,None,'s','31485217',3)]
# line, word, seconds (0 = to the end of the line), big, small, colour
Y='&H45BEFF&';RD='&H4A4AFF&';GR='&H7FD64F&'
OV=[(1,None,0,'₹5,000','60 किलो विदेशी कपड़ा',Y,'₹83'),(1,'₹83',0,'₹83 किलो!','',Y,None),(3,None,0,'120 में 50','फटे या दाग़ी',RD,None),(4,'कोई',0,'पहले से खुली!','',RD,None),(6,'दो',0,'2 टेस्ट','ख़रीदने से पहले',Y,None),(7,'पहला,',0,'टेस्ट 1','तार के नीचे उंगली',Y,'असली'),(7,'असली',0,'असली','उंगली नहीं जाएगी',GR,None),(8,None,0,'खुल चुकी!','उंगली आराम से अंदर',RD,None),(9,None,0,'टेस्ट 2','दोनों हाथों से दबाइए',Y,'असली'),(9,'असली',0,'असली','पत्थर जैसी सख़्त',GR,None),(10,None,0,'नकली','तकिये जैसी नरम',RD,None),(11,None,0,'₹5,000','की बंद भेल मिले तो?',Y,'तो'),(11,'तो',0,'1. बंद\\N2. छाँटकर','कमेंट में लिखिए',Y,None),(12,None,0,'शेयर करें','पानीपत जाने वाले दोस्त को',Y,None)]
shots=[]
for k,(i,w,ty,n,s0) in enumerate(SH): shots.append([0 if not k else fr(cue(i,w)-.04),ty,n,s0])
for k,s in enumerate(shots): s.append(round((shots[k+1][0] if k+1<len(shots) else T)-s[0],2))
ov=[]
for i,w,d,b,sm,c,till in OV:
    a=cue(i,w)-.05 if at[i]>.5 or w else .05; z=cue(i,till)-.07 if till else at[i]+A[i]['dur']+(GAP.get(i,0) if i!=11 else .1)-.05; ov.append([a,z,b,sm,c])
COL='-an -c:v libx264 -preset veryfast -crf 12 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -video_track_timescale 12800'.split()
def src(ty,n): return f'c3/{n}.mp4' if ty=='v' else f'clips/{n}.mp4'
def dur(p): return float(subprocess.check_output(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',p],text=True))
cmd=sys.argv[1] if len(sys.argv)>1 else 'plan'
if cmd=='plan':
    print('total',T); [print(x, ('NEEDS %.2f have %.2f'%(x[3]+x[4],dur(src(x[1],x[2]))) if os.path.exists(src(x[1],x[2])) else '-')) for x in shots]; [print([round(o[0],2),round(o[1],2)]+o[2:4]) for o in ov]; [print(i,round(at[i],2),round(A[i]['dur'],2),'match',round(A[i]['match'],2),A[i]['hyp']) for i in S]
if cmd=='shots':
    os.makedirs('sh',exist_ok=True); L=[]
    for k,(a,ty,n,s0,d) in enumerate(shots):
        o=f'sh/{k:02d}.mp4'; L.append(o); p=src(ty,n); N=round(d*25); have=dur(p)-s0-.04; slow=max(1,d/have)
        if slow>1.35: print('SHORT',n,round(slow,2))
        g='eq=contrast=1.14:saturation=1.14:gamma=1.04,' if ty=='v' else 'eq=contrast=1.05:saturation=1.05:gamma=1.04,'
        z='' if ty=='v' else 'crop=ih*9/16:ih,'
        subprocess.run(['ffmpeg','-v','error','-y','-ss',str(s0),'-i',p,'-vf',f'{z}setpts=(PTS-STARTPTS)*{slow:.4f},fps=25,scale=1080:1920:flags=lanczos,setsar=1,{g}vignette=PI/8,format=yuv420p','-frames:v',str(N),*COL,o],check=True)
        n2=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',o],text=True).strip().strip(','))
        if n2!=N: print('FRAMES',k,n,n2,N)
    open('list.txt','w').write(''.join(f"file '{l}'\n" for l in L))
if cmd=='ass':
    tc=lambda t:'%d:%02d:%05.2f'%(t//3600,t//60%60,t%60)
    H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1080
PlayResY: 1920
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Mukta ExtraBold,124,&H00FFFFFF,&H0,&H00101114,&H90000000,0,0,0,0,100,100,0,0,1,7,3,5,90,90,0,1
Style: Big,Mukta ExtraBold,200,&H0045BEFF,&H0,&H00101114,&H90000000,0,0,0,0,100,100,0,0,1,9,5,8,50,50,0,1
Style: Small,Mukta SemiBold,106,&H00FFFFFF,&H0,&H00101114,&H90000000,0,0,0,0,100,100,0,0,1,6,3,8,50,50,0,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
    ev=[]
    for i,s in S.items():   # captions, up to 3 words at a time, the spoken word lit
        W=[(x[0],at[i]+u,at[i]+v) for x,(u,v) in zip(s['toks'],A[i]['tok'])]; G=[]; c=[]
        for w in W:   # phrases end at punctuation; long ones are split evenly so no word stands alone
            c.append(w)
            if w[0][-1] in '।?!,' or w is W[-1]:
                best=None
                for m in range(1,len(c)+1):
                    cut=[round(k*len(c)/m) for k in range(m+1)]; P=[c[u:v] for u,v in zip(cut,cut[1:])]
                    if max(len(' '.join(x[0] for x in p)) for p in P)<=16 or m==len(c): best=P; break
                if G and len(c)==1 and len(G[-1])<=2 and len(' '.join(x[0] for x in G[-1]+c))<=16: G[-1]+=c
                else: G+=best
                c=[]
        for q,g in enumerate(G):
            e1=G[q+1][0][1] if q+1<len(G) else at[i]+A[i]['dur']+min(.12,GAP.get(i,.3))
            for k,w in enumerate(g):
                a=w[1] if k else g[0][1]-.03; b=g[k+1][1] if k+1<len(g) else e1-(.03 if q+1<len(G) else 0)
                if b-a<.02: continue
                ev.append(f"Dialogue: 1,{tc(a)},{tc(b)},Cap,,0,0,0,,{{\\pos(540,1390)}}"+' '.join(('{\\c&H45BEFF&}'+x[0]+'{\\c&HFFFFFF&}') if j==k else x[0] for j,x in enumerate(g)))
    for a,b,big,sm,c in ov:
        two='\\N' in big; fs=270 if len(big)<=8 else 215 if len(big)<=10 or two else 190
        ev.append(f"Dialogue: 2,{tc(a)},{tc(b)},Big,,0,0,0,,{{\\pos(540,190)\\fs{fs}\\c{c}\\fad(60,60)\\fscx70\\fscy70\\t(0,140,\\fscx106\\fscy106)\\t(140,230,\\fscx100\\fscy100)}}{big}")
        if sm: ev.append(f"Dialogue: 2,{tc(a+.1)},{tc(b)},Small,,0,0,0,,{{\\pos(540,{190+int(fs*(2.05 if two else 1.06))})\\fad(120,60)}}{sm}")
    open('cap.ass','w').write(H+'\n'.join(ev)+'\n'); print(len(ev),'events')
if cmd=='mix':
    import soundfile as sf,librosa
    from scipy.signal import butter,sosfilt
    SR=48000;L=int(T*SR);V=np.zeros(L);B=np.zeros(L);rng=np.random.default_rng(3);db=lambda x:10**(x/20); rms=lambda x:np.sqrt((x**2).mean()+1e-12)
    for i in S:
        x,r=sf.read(f'pt/{i:03d}.wav'); x=librosa.resample(x,orig_sr=r,target_sr=SR); a=int(at[i]*SR); n=min(len(x),L-a); V[a:a+n]+=x[:n]
    V=sosfilt(butter(2,75/(SR/2),'high',output='sos'),V); e=np.abs(V); v0=rms(V[e>.02]); V*=.12/v0; vl=-18.4
    def put(x,t,lev): a=int(max(0,t)*SR); n=min(len(x),L-a); B[a:a+n]+=x[:n]*db(lev)
    C={}
    def hit(n,t,lev):
        if n not in C: x=sf.read(f'sfx/{n}.wav')[0]; x=x.mean(1) if x.ndim>1 else x; C[n]=x/np.abs(x).max()
        put(C[n],t,lev)
    def cl(t,lev,f0,f1,dec,d=.35): q=np.arange(int(d*SR))/SR; x=sosfilt(butter(2,[f0/(SR/2),f1/(SR/2)],'band',output='sos'),rng.standard_normal(len(q)))*np.exp(-q*dec); put(x/np.abs(x).max(),t,lev)
    def ping(t,lev,f,dec): q=np.arange(int(.6*SR))/SR; x=sum(np.sin(2*np.pi*f*r*q)*np.exp(-q*dec*r**.5)/r for r in(1,2.76,5.4,8.9)); put(x/np.abs(x).max(),t,lev)
    for a,b,big,sm,c in ov: hit('s1939' if '₹' in big else 's2182',a,-21)
    for k,(a,ty,n,s0,d) in enumerate(shots):
        if k and k%3==0: hit('s1492',a-.3,-27)
        E=lambda x,f:f(a+x-s0) if 0<=x-s0<d-.05 else None
        if n=='khuli':
            for x in(.55,.85,1.10,1.35): E(x,lambda z:(ping(z,-16,900,14),cl(z,-15,1500,9000,45)))
            for x in np.arange(1.7,3.4,.16): E(x,lambda z:cl(z,-25,180,1800,16))
        if n=='khuli_r':
            for x in np.arange(1.2,3.2,.2): E(x,lambda z:cl(z,-25,180,1800,16))
        if n=='taar_tight':
            for x in(1.9,3.3,4.7): E(x,lambda z:ping(z,-19,520,10))
        if n=='taar_loose': E(2.1,lambda z:cl(z,-22,800,5000,9,.5))
        if n.startswith('press'): E(.55,lambda z:cl(z,-17 if 'tight' in n else -20,70,900 if 'tight' in n else 500,14))
    # music only where nobody speaks: first beat and the last moment
    def music(src0,a,b,lev,fi,fo):
        x=librosa.load('sfx/Desert_City.mp3',sr=SR,offset=src0,duration=b-a)[0]; q=np.arange(len(x))/SR; x=x/rms(x)*np.clip(q/fi,0,1)*np.clip((len(x)/SR-q)/fo,0,1); put(x,a,lev)
    music(float(os.environ.get('M0','20')),END-.05,T,-22,.08,.7)
    sf.write('pre.wav',V+B,SR,subtype='FLOAT')
    def meas(p): o=subprocess.run(['ffmpeg','-hide_banner','-nostats','-i',p,'-af','ebur128=peak=true','-f','null','-'],capture_output=True,text=True).stderr; o=o[o.rindex('Summary'):]; return float(re.search(r'I:\s+(-?[\d.]+)',o)[1]),float(re.search(r'Peak:\s+(-?[\d.]+)',o)[1])
    g=-14-meas('pre.wav')[0]
    for _ in range(4):
        subprocess.run(['ffmpeg','-v','error','-y','-i','pre.wav','-af',f'volume={g}dB,aresample=192000,alimiter=limit=-1.8dB:attack=4:release=60:level=false,aresample=48000','-ac','2','-c:a','pcm_s24le','mix.wav'],check=True); m=meas('mix.wav')
        if abs(m[0]+14)<.2: break
        g+=-14-m[0]
    print('LUFS %.1f TP %.1f'%m)
if cmd=='final':
    subprocess.run(['ffmpeg','-v','error','-y','-f','concat','-safe','0','-i','list.txt','-i','mix.wav','-vf',f'ass=cap.ass,fade=t=out:st={T-.35}:d=0.35,format=yuv420p','-map','0:v','-map','1:a','-c:v','libx264','-preset','medium','-crf','17','-profile:v','high','-r','25','-color_primaries','bt709','-color_trc','bt709','-colorspace','bt709','-color_range','tv','-c:a','aac','-b:a','256k','-ar','48000','-t',str(T),'-movflags','+faststart','reel.mp4'],check=True)
