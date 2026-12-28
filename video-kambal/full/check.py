"""Transcribe takes and score them against the script.  python check.py <part> <parts>"""
import sys,glob,re,difflib,librosa
from faster_whisper import WhisperModel
a,b=map(int,sys.argv[1:3]);L={l.split("|")[0]:l.strip().split("|")[3] for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"}
m=WhisperModel("medium",compute_type="int8",cpu_threads=2);k=lambda s:re.sub(r"[^\u0900-\u097f]","",s).replace("\u093c","")
for f in sorted(glob.glob("audio/v*_*.wav"))[a::b]:
    n=re.search(r"v(\d+)_",f)[1];x=librosa.load(f,sr=16000)[0];t="".join(s.text for s in m.transcribe(x,language="hi",beam_size=2)[0])
    print(n,f[7:-4],round(len(x)/16000,1),round(difflib.SequenceMatcher(None,k(L[n]),k(t)).ratio(),2),t,flush=True)
