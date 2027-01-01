# trims each take, finds word times with ASR, writes align/NNN.json
import sys,os,json,re,difflib,unicodedata,numpy as np,soundfile as sf,librosa
from parse2 import segs
os.makedirs('align',exist_ok=True); os.makedirs('trim',exist_ok=True)
from faster_whisper import WhisperModel
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('TH','2')))
norm=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if c not in '़ँंः' and (unicodedata.category(c)[0] in 'LMN'))
K,NN=(int(a) for a in (sys.argv[1:3] or (0,1)))   # python align.py [part parts]
for s in segs()[K::NN]:
    n=f"{s['i']:03d}"; r=f'raw/{n}.wav'; o=f'align/{n}.json'
    if not os.path.exists(r) or (os.path.exists(o) and os.path.getmtime(o)>os.path.getmtime(r)): continue
    try: x,sr=sf.read(r)
    except Exception: continue
    if x.ndim>1: x=x.mean(1)
    e=librosa.feature.rms(y=x,frame_length=1024,hop_length=240)[0]; db=20*np.log10(e/e.max()+1e-9); k=np.where(db>-38)[0]
    a=max(0,k[0]*240-int(.06*sr)); b=min(len(x),k[-1]*240+int(.16*sr)); x=x[a:b]; fd=int(.012*sr); x[:fd]*=np.linspace(0,1,fd); q=int(.08*sr); x[-q:]*=np.linspace(1,0,q)
    sf.write(f'trim/{n}.wav',x,sr,subtype='PCM_24')
    y=librosa.resample(x.astype('float32'),orig_sr=sr,target_sr=16000)
    ws=[w for g in M.transcribe(y,language='hi',beam_size=1,word_timestamps=True,condition_on_previous_text=False,initial_prompt='राजू, पानीपत, भेल, गठरी, गोदाम, बरसत रोड, दलाल, रेहड़ी, फड़ी, मुंद्रा, किलो, हज़ार')[0] for w in g.words]
    hc='';ht=[]
    for w in ws:
        c=norm(w.word)
        for j,ch in enumerate(c): hc+=ch; ht.append(w.start+(w.end-w.start)*j/len(c))
    best=None
    for form in (1,0):
        sc='';own=[]
        for ti,tk in enumerate(s['toks']):
            for ch in norm(tk[form]): sc+=ch; own.append(ti)
        sm=difflib.SequenceMatcher(None,sc,hc,autojunk=False); xs=[-1];ts=[0.0];mt=0
        for A,B,L in sm.get_matching_blocks():
            mt+=L
            if L>=2:
                for z in range(L): xs.append(A+z); ts.append(ht[B+z])
        if best is None or mt/len(sc)>best[0]: best=(mt/len(sc),sc,own,xs,ts,mt)
    _,sc,own,xs,ts,mt=best
    D=len(x)/sr; xs.append(len(sc)); ts.append(D-.12); ts=np.maximum.accumulate(ts)
    st=np.interp(np.arange(len(sc)+1),xs,ts); T=[]
    for ti in range(len(s['toks'])):
        ix=[q for q,oo in enumerate(own) if oo==ti]
        if ix: T.append([round(float(st[ix[0]]),3),round(float(st[ix[-1]+1]),3)])
        else: T.append([T[-1][1]]*2 if T else [0,0])
    g=librosa.feature.rms(y=x,frame_length=2048,hop_length=480)[0]; qd=20*np.log10(g/g.max()+1e-9)<-36
    run=mx=0
    for v in qd: run=run+1 if v else 0; mx=max(mx,run)
    json.dump(dict(dur=D,tok=T,match=mt/len(sc),pause=mx*.01,hyp=' '.join(w.word.strip() for w in ws)),open(o,'w'),ensure_ascii=False)
    print(n,round(D,2),'match',round(mt/len(sc),3),'wps',round(len(s['say'].split())/D,2),'maxpause',round(mx*.01,2),flush=True)
