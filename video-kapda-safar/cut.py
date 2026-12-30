# ch/GG.wav -> raw/NNN.wav: finds each line's end with ASR and cuts in the quietest spot
import os,sys,difflib,unicodedata,numpy as np,soundfile as sf,librosa
from parse2 import segs
from tts import G
from faster_whisper import WhisperModel
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=int(os.environ.get('TH','4'))); S={s['i']:s for s in segs()}; os.makedirs('raw',exist_ok=True)
norm=lambda s:''.join(c for c in unicodedata.normalize('NFD',s) if c not in '़ँंः' and unicodedata.category(c)[0] in 'LMN')
for g,(a,b) in enumerate(G,1):
    f=f'ch/{g:02d}.wav'; last=f'raw/{b:03d}.wav'
    if not os.path.exists(f) or (os.path.exists(last) and os.path.getmtime(last)>os.path.getmtime(f)): continue
    x,sr=sf.read(f); y=librosa.resample(x.astype('float32'),orig_sr=sr,target_sr=16000)
    ws=[w for z in M.transcribe(y,language='hi',beam_size=5,word_timestamps=True,condition_on_previous_text=False)[0] for w in z.words]; hc='';ht=[]
    for w in ws:
        c=norm(w.word)
        for j,ch in enumerate(c): hc+=ch; ht.append(w.start+(w.end-w.start)*j/len(c))
    sc='';end=[]
    for i in range(a,b+1): sc+=norm(S[i]['say']); end.append(len(sc))
    sm=difflib.SequenceMatcher(None,sc,hc,autojunk=False); xs=[-1];ts=[0.];mt=0
    for A,B,L in sm.get_matching_blocks():
        mt+=L
        if L>=2:
            for z in range(L): xs.append(A+z); ts.append(ht[B+z])
    xs.append(len(sc)); ts.append(len(x)/sr); e=librosa.feature.rms(y=x,frame_length=1024,hop_length=240)[0]; e=np.convolve(e,np.ones(9)/9,'same'); cut=[0]
    for k in end[:-1]:
        t=np.interp(k,xs,ts); p,q=int(max(cut[-1]/sr+.4,t-.55)*sr/240),int((t+.55)*sr/240); cut.append(int((p+np.argmin(e[p:q]))*240)); print('   line end',round(t,2),'cut',round(cut[-1]/sr,2),'level',round(20*np.log10(e[cut[-1]//240]/e.max()+1e-6)))
    cut.append(len(x))
    for n,i in enumerate(range(a,b+1)): sf.write(f'raw/{i:03d}.wav',x[cut[n]:cut[n+1]],sr)
    print('GRP',g,'match',round(mt/len(sc),3),'len',round(len(x)/sr,1),'\n  >',''.join(w.word for w in ws),flush=True)
