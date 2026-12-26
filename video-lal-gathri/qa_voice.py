import json,re,sys,difflib,librosa
from faster_whisper import WhisperModel
m=WhisperModel("small",compute_type="int8",cpu_threads=2)
k,n=int(sys.argv[1]),int(sys.argv[2]);nz=lambda s:re.sub(r"[^\u0904-\u0939\u093e-\u094c]","",s.replace("़",""))
for s in json.load(open("timeline.json"))["shots"]:
    for l in s["lines"]:
        if l["n"]%n!=k:continue
        y,_=librosa.load(f"audio/l{l['n']:03d}.wav",sr=16000)
        h="".join(x.text for x in m.transcribe(y,language="hi",beam_size=1)[0]);r=difflib.SequenceMatcher(None,nz(l["text"]),nz(h)).ratio()
        if r<.72:print(l["n"],l["sp"],round(r,2),l["text"],"=>",h,flush=True)
print("done",k)
