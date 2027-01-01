# ASR check + word times; lengthens sentence pauses for a documentary pace; writes narration + timeline
import sys,json,glob,difflib,re,numpy as np,soundfile as sf,os
sys.path.insert(0,'work'); from segs import S
from faster_whisper import WhisperModel
m=WhisperModel('models/wt',device='cpu',compute_type='int8',cpu_threads=4)
norm=lambda w:re.sub(r'[^\u0900-\u097F0-9a-z]','',w.lower()).replace('़','').replace('ँ','ं')
SR=48000; out=[np.zeros(int(.35*SR))]; cur=.35; W=[]; seg=[]
def rms(x):
    f=x[:len(x)//4800*4800].reshape(-1,4800); r=np.sqrt((f**2).mean(1)); return np.sqrt((r[r>r.max()*.1]**2).mean())
lv=[]; A=[]
for i in range(len(S)):
    x,sr=sf.read(f'raw/{i:02d}.wav'); assert sr==SR; lv.append(rms(x)); A.append(x)
med=np.median(lv)
for i,(st,t) in enumerate(S):
    x=A[i]*np.clip(med/lv[i],.6,1.6)
    import torch,torchaudio
    x16=torchaudio.functional.resample(torch.tensor(A[i],dtype=torch.float32),SR,16000).numpy()
    sg,_=m.transcribe(x16,language='hi',word_timestamps=True,beam_size=5,condition_on_previous_text=False)
    h=[(norm(w.word),w.start,w.end) for s in sg for w in s.words if norm(w.word)]
    ref=t.split(); rn=[norm(w) for w in ref]
    sm=difflib.SequenceMatcher(None,''.join(rn),''.join(a for a,_,_ in h)).ratio()
    print(i,round(len(x)/SR,1),'match',round(sm,2),'|',' '.join(a for a,_,_ in h)[:400],flush=True)
    # char-level map -> word times
    hc=[];
    for a,b,e in h:
        for k in range(len(a)): hc.append(b+(e-b)*k/len(a))
    hc.append(h[-1][2]); M=difflib.SequenceMatcher(None,''.join(rn),''.join(a for a,_,_ in h),autojunk=False)
    px,py=[0],[h[0][1]]
    for a,b,n in M.get_matching_blocks():
        for k in range(n):
            px.append(a+k+.01); py.append(hc[b+k])
    px.append(len(''.join(rn))+.02); py.append(h[-1][2]); py=np.maximum.accumulate(py)
    c=0; tm=[]
    for w in rn: tm.append(float(np.interp(c,px,py))); c+=len(w)
    # trim ends
    e=np.abs(x); th=.012; nz=np.where(e>th)[0]; a0=max(0,nz[0]-int(.04*SR)); a1=min(len(x),nz[-1]+int(.18*SR))
    # insert room-tone free silence at sentence ends, placed at the quietest point
    cuts=[]
    for k,w in enumerate(ref[:-1]):
        if w[-1] in '।?!':
            g=tm[k+1]; lo,hi=int((g-.45)*SR),int((g+.1)*SR); lo=max(lo,a0); win=480*3
            f=[np.sqrt((x[q:q+win]**2).mean()) for q in range(lo,hi-win,240)]
            if f and min(f)<.012*3: cuts.append((lo+240*int(np.argmin(f))+win//2,.28 if w[-1]=='।' else .38))
    st0=cur; p=a0; off=cur-a0/SR; offs=[(0,off)]
    for q,d in cuts:
        y=x[p:q].copy(); n=240; y[-n:]*=np.linspace(1,0,n)
        if p!=a0: y[:n]*=np.linspace(0,1,n)
        out+= [y,np.zeros(int(d*SR))]; off+=d; offs.append((q/SR,off)); p=q
    y=x[p:a1].copy(); y[-960:]*=np.linspace(1,0,960); out.append(y)
    for k,w in enumerate(ref): W.append((w,tm[k]+[o for s,o in offs if tm[k]>=s-.05][-1],i))
    cur=sum(len(z) for z in out)/SR; seg.append((st0,cur)); gap=3.0 if i==0 else .7; out.append(np.zeros(int(gap*SR))); cur+=gap
out.append(np.zeros(int(4.3*SR))); o=np.concatenate(out); o*=.5/np.abs(o).max()
sf.write('audio/voice_raw.wav',o,SR,subtype='PCM_24'); json.dump(dict(words=W,seg=seg,total=len(o)/SR),open('work/tl.json','w'),ensure_ascii=False); print('total',round(len(o)/SR,1))
