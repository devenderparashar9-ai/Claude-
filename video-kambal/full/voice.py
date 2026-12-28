"""script.txt -> audio/v<scene>_<seed>.wav (VoxCPM2).  python voice.py <seed> [5,17]   resumes; skips files that exist"""
import os,sys,torch,numpy as np,soundfile as sf
torch.set_num_threads(4)
from voxcpm import VoxCPM
os.makedirs("audio",exist_ok=True)
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"]
seed=int(sys.argv[1]);only=set(sys.argv[2].split(",")) if len(sys.argv)>2 else None
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False,device="cpu");SR=m.tts_model.sample_rate
for n,_,e,x in L:
    f=f"audio/v{n}_{seed}.wav"
    if os.path.exists(f) or (only and n not in only):continue
    torch.manual_seed(seed+int(n))
    w=np.asarray(m.generate(text=f"({e}){x}",reference_wav_path="../refs/N.wav",cfg_value=2.0,inference_timesteps=10,max_len=int(len(x)/13.5*1.6*6.25)+8,retry_badcase=False)).reshape(-1)
    sf.write(f,w,SR);print("V",n,round(len(w)/SR,1),flush=True)
print("VDONE",flush=True)
