"""script.txt -> audio/v<scene>_<seed>.wav (VoxCPM2, CPU). One take per scene."""
import os,sys,torch,numpy as np,soundfile as sf
torch.set_num_threads(4)
from voxcpm import VoxCPM
os.makedirs("audio",exist_ok=True)
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False,device="cpu");SR=m.tts_model.sample_rate
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l]
for seed in map(int,sys.argv[1:]):
    for n,(e,x) in enumerate(L,1):
        torch.manual_seed(seed+n)
        w=np.asarray(m.generate(text=f"({e}){x}",reference_wav_path="refs/N.wav",cfg_value=2.0,inference_timesteps=12,max_len=100,retry_badcase=False)).reshape(-1)
        sf.write(f"audio/v{n}_{seed}.wav",w,SR);print("V",n,seed,round(len(w)/SR,2),flush=True)
print("VDONE",flush=True)
