"""Word times for every chosen take -> words.json {scene: [[word,start,end],...]} (seconds inside the tightened take)
python words.py <part> <parts> [medium 3,16]   the optional retake with a bigger model writes w9<part>.json, which wins"""
import sys,re,json,difflib,librosa,numpy as np
from faster_whisper import WhisperModel
a,b=map(int,sys.argv[1:3]);src=open("../build.py").read();exec(src[src.index("def tight"):src.index('os.makedirs("out"')])
PICK={10:90,25:90,35:90}
L={i+1:l.strip().split("|")[1] for i,l in enumerate(open("../script.txt",encoding="utf8"))}|{int(l.split("|")[0]):l.strip().split("|")[3] for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"}
m=WhisperModel(sys.argv[3] if len(sys.argv)>3 else "small",compute_type="int8",cpu_threads=2);norm=lambda s:re.sub(r"[^\u0900-\u097f]","",s).replace("\u093c","");R={}
for n in ([int(q) for q in sys.argv[4].split(",")] if len(sys.argv)>4 else list(L))[a::b]:
    x,_=librosa.load(f"../audio/v{n}_5.wav" if n<5 else f"audio/v{n}_{PICK.get(n,5)}.wav",sr=48000);x=tight(x,48000);D=len(x)/48000
    hc,ht="",[]
    for s in m.transcribe(librosa.resample(x,orig_sr=48000,target_sr=16000),language="hi",beam_size=3 if len(sys.argv)>3 else 1,word_timestamps=True,condition_on_previous_text=False)[0]:
        for w in s.words:
            t=norm(w.word);hc+=t;ht+=[w.start+(w.end-w.start)*i/max(1,len(t)) for i in range(len(t))]
    W=L[n].replace("..."," ... ").split();W=[w for w in W if w!="..."];sc="".join(norm(w) for w in W)
    px,py=[0],[.03]
    for i,j,k in difflib.SequenceMatcher(None,sc,hc,autojunk=False).get_matching_blocks():
        if k>=2:
            for q in(0,k-1):
                if i+q>px[-1] and ht[j+q]>=py[-1]:px.append(i+q);py.append(ht[j+q])
    if px[-1]<len(sc):px.append(len(sc));py.append(max(D-.05,py[-1]))
    p=0;o=[]
    for w in W:q=p+len(norm(w));o.append([w,round(float(np.interp(p,px,py)),2),round(float(np.interp(q,px,py)),2)]);p=q
    R[n]=o;print(n,round(D,1),round(difflib.SequenceMatcher(None,sc,hc,autojunk=False).ratio(),2),flush=True)
json.dump(R,open(f"out/w{'9' if len(sys.argv)>3 else ''}{a}.json","w"),ensure_ascii=False)
