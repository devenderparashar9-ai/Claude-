"""whisper se jaanch: kaun si line galat/dhundhli hai.  python qa_voice.py [5,17]"""
import re,sys,os,difflib,librosa
from faster_whisper import WhisperModel
m=WhisperModel("small",compute_type="int8",cpu_threads=4);nz=lambda s:re.sub(r"[^\u0904-\u0939\u093e-\u094c]","",s.replace("़",""))
L=[l.strip().split("|") for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"];only=set(map(int,sys.argv[1].split(","))) if len(sys.argv)>1 else range(len(L))
for n in only:
    y,_=librosa.load(f"audio/r{n:03d}.wav",sr=16000);h="".join(x.text for x in m.transcribe(y,language="hi",beam_size=2,condition_on_previous_text=False)[0]);r=difflib.SequenceMatcher(None,nz(L[n][1]),nz(h)).ratio()
    print("Q",n,L[n][0],round(r,2),round(len(y)/16000,1),L[n][1],"=>",h,flush=True)
