"""script.txt -> audio/rNNN.wav (VoxCPM2, CPU).  python voice_gen.py [5,7 40] = sirf ye lines, naye seed se"""
import sys,os,time,torch,numpy as np,soundfile as sf
torch.set_num_threads(4)
E=["intriguing storyteller talking to a friend, playful suspense, lively rise and fall","loud, mocking, laughing neighbour, very amused","amused, then suddenly quiet and mysterious, slow","elderly man, warm chuckle, affectionate, then curious, lively rise and fall","excited, overconfident, energetic","elderly man, firm, serious, slow, knowing","curious, mysterious storyteller, building suspense","clear, engaging, lively storyteller","engaging, then slow, mysterious and suspenseful","elderly man, secretive, then raising voice in stern warning, dramatic","puzzled, innocent, curious","serious, dramatic storyteller, tense","hushed, slow, deeply suspenseful"]
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"]
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False,device="cpu");SR=m.tts_model.sample_rate
def g(p,x,r,seed,cap):
    torch.manual_seed(seed);return np.asarray(m.generate(text=f"({p}){x}",reference_wav_path=r,cfg_value=2.0,inference_timesteps=10,max_len=cap,retry_badcase=False)).reshape(-1)
os.path.exists("refs/K.wav") or sf.write("refs/K.wav",g("Elderly Indian man, about seventy, deep warm slightly raspy village grandfather voice, natural and expressive","अरे बेटा, धंधा पैसे से नहीं, हिसाब से चलता है। आ बैठ, तुझे एक बात बताता हूँ।",None,3,70),SR)
os.path.exists("audio/laugh.wav") or sf.write("audio/laugh.wav",g("laughing out loud, hearty","हा हा हा हा हा!","refs/G.wav",4,18),SR)
only=list(map(int,sys.argv[1].split(","))) if len(sys.argv)>1 else None;base=int(sys.argv[2]) if len(sys.argv)>2 else 5
for n,p in enumerate(L):
    o=f"audio/r{n:03d}.wav" if base==5 else f"audio/t{n:03d}_{base}.wav"
    if (only is None and os.path.exists(o)) or (only and n not in only):continue
    x=p[1];est=len(x)/13.5+.3;t=time.time();best=None
    for k in range(4):
        cap=int((est*1.5+.6)*6.25);w=g(E[n],x,f"refs/{p[0]}.wav",base+k*17,cap);d=len(w)/SR;bad=d>=cap/6.25*.95 or d<est*.5
        s=abs(d-est)+(9 if bad else 0)
        if best is None or s<best[0]:best=(s,w)
        if not bad:break
    sf.write(o,best[1],SR);print("L",n,p[0],round(len(best[1])/SR,1),"est",round(est,1),"try",k+1,round(time.time()-t),"BAD" if best[0]>=9 else "",flush=True)
print("L done",flush=True)
