# tightens long pauses and the overall pace a little: trim/+align/ -> pt/+pa/ (word times follow)
import json,glob,os,subprocess,numpy as np,soundfile as sf,librosa
K=1.06; MAX=.40; os.makedirs('pt',exist_ok=True); os.makedirs('pa',exist_ok=True); a0=a1=0
for f in sorted(glob.glob('trim/*.wav')):
    n=os.path.basename(f)[:-4]; x,sr=sf.read(f); J=json.load(open(f'align/{n}.json')); h=int(.01*sr)
    e=librosa.feature.rms(y=x,frame_length=2*h,hop_length=h)[0]; q=20*np.log10(e/e.max()+1e-9)<-34; keep=np.ones(len(x),bool); i=0
    while i<len(q):
        if q[i]:
            j=i
            while j<len(q) and q[j]: j+=1
            L=(j-i)*h
            if L>MAX*sr and i>0 and j<len(q): c=int(L-MAX*sr); s=i*h+int(MAX*sr*.55); keep[s:s+c]=False
            i=j
        else: i+=1
    ix=np.where(keep)[0]; br=np.where(np.diff(ix)>1)[0]; y=x[keep].copy(); w=int(.012*sr)
    for b in br: r=np.linspace(0,1,w); y[b+1-w:b+1]*=r[::-1]; y[b+1:b+1+w]*=r
    m=np.cumsum(keep)/sr/K; at=lambda t:round(float(m[min(len(m)-1,max(0,int(t*sr)))]),3)
    sf.write('pt/t.tmp.wav',y,sr,subtype='PCM_24'); subprocess.run(['ffmpeg','-v','error','-y','-i','pt/t.tmp.wav','-af',f'rubberband=tempo={K}:formant=preserved:pitchq=quality','-ar',str(sr),'-c:a','pcm_s24le',f'pt/{n}.wav'],check=True)
    J['tok']=[[at(u),at(v)] for u,v in J['tok']]; a0+=J['dur']; J['dur']=sf.info(f'pt/{n}.wav').duration; a1+=J['dur']; json.dump(J,open(f'pa/{n}.json','w'),ensure_ascii=False)
os.remove('pt/t.tmp.wav'); print('speech',round(a0,1),'->',round(a1,1))
