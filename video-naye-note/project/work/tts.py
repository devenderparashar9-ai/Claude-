import sys,time,torch,numpy as np,soundfile as sf,os
sys.path.insert(0,'work'); from segs import S
torch.set_num_threads(4)
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained('models/vox',load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate
seed=int(os.environ.get('SEED',500)); only=[int(x) for x in sys.argv[1:]] or range(len(S))
for i in only:
    st,t=S[i]; est=len(t)/12.5+.5; best=None; t0=time.time()
    for k in range(3):
        torch.manual_seed(seed+i+k*31)
        w=np.asarray(m.generate(text=f"({st}){t}",reference_wav_path="refs/doc.wav",cfg_value=2.0,inference_timesteps=10,max_len=int(est*1.7*6.25)+10,retry_badcase=False)).reshape(-1); d=len(w)/sr
        q=abs(d/est-1); best=(q,w) if best is None or q<best[0] else best
        if .6<d/est<1.5: break
    sf.write(f'raw/{i:02d}.wav',best[1],sr); print('SEG',i,round(len(best[1])/sr,1),'est',round(est,1),'try',k+1,'took',round(time.time()-t0),flush=True)
print('ALLDONE',flush=True)
