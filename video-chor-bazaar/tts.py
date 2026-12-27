# script.txt -> raw/NNN.wav (VoxCPM2, CPU). python tts.py [line numbers to redo]
import os,sys,time,random,torch,numpy as np,soundfile as sf
from parse import segs
torch.set_num_threads(4)
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained(os.environ.get('VOX','openbmb/VoxCPM2'),load_denoiser=False,optimize=False,device='cpu'); sr=m.tts_model.sample_rate; os.makedirs('raw',exist_ok=True)
ST=dict(hook="intriguing storyteller talking to a friend, playful suspense, lively rise and fall",explain="friendly, curious, conversational storyteller, lively and warm",case="engaging, energetic, amused storyteller",play="playful, teasing, smiling, energetic storyteller",tension="serious, tense, honest tone, emphatic",sad="nostalgic, softer, a little sad, slow",close="warm, sincere, confident, smiling")
only=[int(x) for x in sys.argv[1:]]
for s in segs():
    f=f"raw/{s['i']:03d}.wav"
    if (only and s['i'] not in only) or (not only and os.path.exists(f)): continue
    est=len(s['say'])/13.5+.3; best=None; t=time.time()
    for k in range(3):
        torch.manual_seed(1000+s['i']+k*31+(random.randint(1,9999) if only else 0))
        w=np.asarray(m.generate(text=f"({ST[s['st']]}){s['say']}",reference_wav_path="refs/N.wav",cfg_value=2.0,inference_timesteps=10,max_len=int(est*1.7*6.25)+10,retry_badcase=False)).reshape(-1); d=len(w)/sr
        q=abs(d/est-1); best=(q,w) if best is None or q<best[0] else best
        if .6<d/est<1.5: break
    sf.write(f,best[1],sr); print('SEG',s['i'],round(len(best[1])/sr,1),'est',round(est,1),'try',k+1,round(time.time()-t),flush=True)
print('ALLDONE')
