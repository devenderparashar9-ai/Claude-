"""naye take (tNNN_seed.wav) mein se whisper ke hisaab se sabse saaf chuno -> rNNN.wav.   python pick.py 5,17 [keep]"""
import sys,glob,re,shutil,difflib,librosa
from faster_whisper import WhisperModel
m=WhisperModel("small",compute_type="int8",cpu_threads=4);nz=lambda s:re.sub(r"[^\u0904-\u0939\u093e-\u094c0-9]","",s.replace("़",""))
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"];L={int(q[4]) if len(q)>4 else i:q for i,q in enumerate(L)}
for n in map(int,sys.argv[1].split(",")):
    B=[]
    for f in sorted(glob.glob(f"audio/t{n:03d}_*.wav"))+([f"audio/r{n:03d}.wav"] if "keep" in sys.argv else []):
        y,_=librosa.load(f,sr=16000);h="".join(x.text for x in m.transcribe(y,language="hi",beam_size=3,condition_on_previous_text=False)[0]);r=difflib.SequenceMatcher(None,nz(L[n][1]),nz(h)).ratio();B.append((r,f));print("P",n,round(r,2),round(len(y)/16000,1),f[-7:],h,flush=True)
    if not B:continue
    b=max(B);print("  chuna",b,flush=True)
    if "/t" in b[1]:shutil.copy(b[1],f"audio/r{n:03d}.wav")
