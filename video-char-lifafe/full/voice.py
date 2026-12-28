"""script.txt -> audio/tNNN_seed.wav (VoxCPM2).  python voice.py <seed> [5,17]   full/ folder se"""
import torch,numpy as np,soundfile as sf,sys,os
torch.set_num_threads(4)
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False,device="cpu");SR=m.tts_model.sample_rate
def gen(t,ref,cap,seed):torch.manual_seed(seed);return np.asarray(m.generate(text=t,reference_wav_path=ref,cfg_value=2.0,inference_timesteps=10,max_len=cap,retry_badcase=False)).reshape(-1)
R={"S":"middle-aged Indian man, busy cloth wholesaler, gruff deep voice","B":"young Indian college boy, bright casual voice","W":"young Indian college girl, sweet cheerful voice","P":"Indian male college teacher, formal clear mature voice"}
for k,d in R.items():
    if not os.path.exists(f"../refs/{k}.wav"):sf.write(f"../refs/{k}.wav",gen(f"({d})नमस्ते, कैसे हो आप? आज बाज़ार में बहुत भीड़ है, चलो अंदर बैठकर बात करते हैं।",None,90,5),SR);print("ref",k,flush=True)
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"];L={int(q[4]):q for q in L};s=int(sys.argv[1]);W=list(map(int,sys.argv[2].split(","))) if len(sys.argv)>2 else list(L)
for n in W:
    f=f"audio/t{n:03d}_{s}.wav"
    if os.path.exists(f) or (len(sys.argv)<3 and os.path.exists(f"audio/r{n:03d}.wav")):continue
    l=L[n];a=gen(f"({l[3]}){l[1]}",f"../refs/{l[0]}.wav",len(l[1])+22,s+n);sf.write(f,a,SR);print("OK",n,l[0],round(len(a)/SR,1),flush=True)
print("VDONE",flush=True)
