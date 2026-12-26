"""script.txt -> audio/rNNN.wav  (VoxCPM2, Apache-2.0, CPU). Har line ka apna bhaav. Bani hui line chhod deta hai.
   python voice_gen.py            sab baaki lines
   python voice_gen.py 5,17 40    sirf ye lines, naye seed (40) se"""
import sys,os,time,torch,numpy as np,soundfile as sf
torch.set_num_threads(4)
E={0:"intriguing storyteller, building suspense",1:"casual, friendly customer",2:"embarrassed, disappointed, slow",3:"warm storyteller, conversational",4:"engaging, energetic storyteller",5:"curious, building suspense",6:"brisk, then slow and ominous",7:"elderly woman, wise, teasing, affectionate, slow",8:"mysterious, inviting, slow",9:"honest storyteller, serious",10:"intriguing storyteller, soft",11:"curious, innocent",12:"elderly woman, teasing, secretive, slow",13:"clear, building storyteller",14:"excited, proud, happy",15:"elderly woman, calm, probing, slow",16:"clear, serious",17:"suspenseful, slow, emphatic",18:"shocked, slow realisation",19:"elderly woman, wise, heavy, slow",20:"grand, impressed storyteller",21:"amused, smiling storyteller",22:"laughing in disbelief, surprised",23:"elderly woman, warm storyteller, nostalgic, smiling",24:"impressed, then knowing and slow",25:"brisk, clear, engaging",26:"honest, clear",27:"amused, slightly suspicious storyteller",28:"loud, jovial, smooth talking businessman",29:"tense, quick",30:"elderly woman, firm, sharp, slow",31:"serious, dramatic",32:"elderly woman, teasing, wise",33:"clear, explaining, interested",34:"curious, thoughtful",35:"elderly woman, firm, caring",36:"clear, friendly, explaining",37:"serious, dramatic",38:"suspenseful, slow",39:"shocked, loud surprise",40:"stunned, serious, slow",41:"curious, explaining",42:"serious, revealing",43:"elderly woman, firm, instructive, slow",44:"ominous, slow, smiling",45:"clear, comparing",46:"casual, careless",47:"serious, building",48:"elderly woman, wise, heartfelt, slow",49:"loud, impressed, curious businessman",50:"quiet, mysterious, sad, slow",51:"confident, clear storyteller",52:"satisfied, brisk",53:"clear, helpful",54:"worried, slow",55:"frustrated, sad, tired",56:"elderly woman, smiling, mysterious",57:"engaging, playful, curious",58:"excited, triumphant",59:"energetic, happy storyteller",60:"happy, impressed",61:"hopeful, curious",62:"elderly woman, clever, smiling",63:"grand, amused storyteller",64:"loud, strong, happy wrestler",65:"thrilled, satisfied",66:"profound, slow, emphatic",67:"warm, light storyteller",68:"elderly woman, teasing, wise",69:"brisk, cheerful",70:"clear, building",71:"clear, impressed",72:"clear, satisfied",73:"honest, warm, slow",74:"quiet, intimate, slow",75:"soft, gentle, curious",76:"hushed, sad, very slow",77:"elderly woman, quiet, emotional, slow",78:"elderly woman, pained, remembering, slow",79:"sad, soft, slow",80:"elderly woman, voice breaking, loving, slow",81:"emotional, loving, soft",82:"warm, proud, happy",83:"clear, engaging",84:"firm, clear",85:"firm, clear",86:"firm, knowing",87:"firm, wise, slow",88:"honest, caring, sincere",89:"friendly, playful, smiling",90:"profound, slow, thoughtful"}
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"]
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("openbmb/VoxCPM2",load_denoiser=False,optimize=False,device="cpu");SR=m.tts_model.sample_rate
def g(p,x,r,seed,cap):
    torch.manual_seed(seed);return np.asarray(m.generate(text=f"({p}){x}",reference_wav_path=r,cfg_value=2.0,inference_timesteps=10,max_len=cap,retry_badcase=False)).reshape(-1)
os.path.exists("refs/U.wav") or sf.write("refs/U.wav",g("Elderly Indian woman, about sixty five, warm raspy witty village voice, natural and expressive","अरे बेटा, जूते का धंधा चमक देखकर नहीं होता। पहले पैर देख, फिर डिब्बा खोल।",None,3,70),SR)
os.path.exists("refs/T.wav") or sf.write("refs/T.wav",g("Young Indian man, twenty four, soft natural innocent voice","नमस्ते भैया, आइए ना। क्या दिखाऊँ आपको? बहुत अच्छा माल आया है।",None,3,60),SR)
os.path.exists("refs/G.wav") or os.replace("refs/S.wav","refs/G.wav")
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
