"""script.txt -> audio/rNNN.wav  (VoxCPM2, Apache-2.0, CPU). Har line ka apna bhaav. Bani hui line chhod deta hai.
   python voice_gen.py            sab baaki lines
   python voice_gen.py 5,17 40    sirf ye lines, naye seed (40) se"""
import sys,os,time,torch,numpy as np,soundfile as sf
torch.set_num_threads(4)
E={0:"calm storyteller, intriguing",1:"serious, mysterious",2:"curious, intimate",3:"suspenseful, slow, emphatic",4:"warm storyteller, conversational",5:"puzzled, curious",6:"intriguing, building curiosity",7:"calm, descriptive",8:"curious, polite",9:"sad, heavy hearted, slow",10:"nostalgic, proud and sad",11:"surprised, concerned",12:"deep, wise, slow, emotional",13:"engaging, energetic storyteller",14:"honest, friendly",
15:"clear, friendly, explaining",16:"curious, cheerful",17:"amused, chuckling",18:"shocked",19:"amused, warm, smiling",20:"clear, explaining",21:"curious, building suspense",22:"brisk, clear",23:"brisk, clear",24:"clear, building",25:"surprised, laughing in disbelief",26:"calm, smiling, knowing",27:"mysterious, revealing a secret",28:"clear, impressed",29:"satisfied, emphatic",30:"excited, explaining",31:"ominous, slow",32:"tense, quiet night, suspense",33:"very excited, hurried",34:"calm, worried elder brother",35:"overconfident, excited",
36:"intriguing, clear",37:"clear, explaining",38:"excited, impressed",39:"smiling, impressed",40:"ominous, slow, suspenseful",41:"loud, jovial, smooth talking businessman",42:"thrilled, generous, loud",43:"worried, slow, serious",44:"direct, friendly, engaging",45:"light, relieved",46:"ominous, slow",47:"fast, rising excitement",48:"brisk, then quiet and calm",49:"mocking, arrogant, laughing",
50:"tense, serious",51:"clear, impressed",52:"confused, curious",53:"calm, serious, wise",54:"slow, building shock",55:"serious, grave",56:"grave, slow",57:"shocked, slow, emphatic",58:"stunned realisation, slow",59:"calm, admiring",60:"wise, slow, heartfelt",61:"tense storyteller",62:"hushed, shocked, very slow",63:"broken, panicked, near tears",64:"grave, sad",65:"clear, serious, building",66:"shocked, slow, emphatic",67:"very sad, slow, quiet",
68:"curious, gentle",69:"calm, intriguing",70:"firm, wise, slow",71:"firm, wise, slow",72:"firm, serious, emotional",73:"clear, caring advice",74:"mysterious, quiet",75:"shocked, slow",76:"stunned, hurt, whispering",77:"pained, remembering, slow",78:"voice breaking, deep regret, slow",79:"gentle, confused",80:"quiet, emotional",81:"emotional, determined, slow",82:"emotional, loving, slow, voice trembling",83:"soft, emotional evening mood",84:"choked up, regretful",85:"close to tears, grateful, slow",86:"warm, hopeful",87:"happy, proud, warm",88:"cheerful, confident, smiling",89:"honest, sincere, caring",90:"thoughtful, slow, direct",91:"engaging, curious",92:"friendly, smiling",93:"profound, slow, heartfelt"}
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"]
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False,device="cpu");SR=m.tts_model.sample_rate
def g(p,x,r,seed,cap):
    torch.manual_seed(seed);return np.asarray(m.generate(text=f"({p}){x}",reference_wav_path=r,cfg_value=2.0,inference_timesteps=10,max_len=cap,retry_badcase=False)).reshape(-1)
if not os.path.exists("refs/B.wav"):sf.write("refs/B.wav",g("Middle aged Indian businessman, loud jovial heavy voice","सोहन भाई! सारी बोरी मैं उठा लेता हूँ। बस, पैसा नब्बे दिन में।",None,3,70),SR)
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
