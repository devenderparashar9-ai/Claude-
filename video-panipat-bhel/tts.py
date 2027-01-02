# script.txt -> ch/GG.wav (VoxCPM2, CPU): whole paragraphs in one breath, one fixed voice (refs/V.wav), so pitch and mood carry across lines
# python tts.py [group numbers to redo]; then cut.py splits them back into raw/NNN.wav
import os,sys,time,random,torch,librosa,numpy as np,soundfile as sf
from parse2 import segs
G=[(1, 3), (4, 6), (7, 9), (10, 11), (12, 13), (14, 16), (17, 18), (19, 20), (21, 23), (24, 26), (27, 29), (30, 32), (33, 35), (36, 38), (39, 40), (41, 42), (43, 45), (46, 47), (48, 50), (51, 53), (54, 55), (56, 56)]
if __name__=='__main__':
    torch.set_num_threads(4)
    from voxcpm import VoxCPM
    m=VoxCPM.from_pretrained(os.environ.get('VOX','models/vox'),load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; os.makedirs('ch',exist_ok=True); S={s['i']:s for s in segs()}
    ST='(warm male documentary storyteller, natural conversational Hindi, expressive rise and fall)'; only=[int(x) for x in sys.argv[1:]]
    def pitch(w):
        y=librosa.resample(w.astype('float32'),orig_sr=sr,target_sr=16000); f,v,_=librosa.pyin(y,fmin=70,fmax=380,sr=16000,hop_length=512); return float(np.median(f[v]))
    for g,(a,b) in enumerate(G,1):
        f=f'ch/{g:02d}.wav'
        if (only and g not in only) or os.path.exists(f): continue
        txt=' '.join(S[i]['say'] for i in range(a,b+1)); est=len(txt)/13.8+.5; best=None; t=time.time()
        for k in range(2):
            torch.manual_seed(500+g+k*31+(random.randint(1,9999) if only else 0)); w=np.asarray(m.generate(text=ST+txt,reference_wav_path='refs/V.wav',cfg_value=2.0,inference_timesteps=10,max_len=int(est*1.6*6.25)+10,retry_badcase=False)).reshape(-1)
            d=len(w)/sr; p=pitch(w); q=abs(12*np.log2(p/178))/3+abs(d/est-1); best=(q,w,p) if best is None or q<best[0] else best
            if q<.95: break
        sf.write(f,best[1],sr); print('GRP',g,round(len(best[1])/sr,1),'est',round(est,1),'pitch',round(best[2]),'q',round(best[0],2),'try',k+1,round(time.time()-t),flush=True)
    print('ALLDONE')
