import sys,wave,json,numpy as np
from faster_whisper import WhisperModel
m=WhisperModel("large-v3",device="cpu",compute_type="int8",cpu_threads=2)
for x in sys.argv[1]:
  w=wave.open(x+".wav");a=np.frombuffer(w.readframes(w.getnframes()),np.int16).astype(np.float32)/32768
  s,i=m.transcribe(a,word_timestamps=True,language="hi",beam_size=2)
  r=[(k.word.strip(),round(k.start,2),round(k.end,2)) for g in s for k in g.words]
  json.dump(r,open(x+".json","w"),ensure_ascii=False); print("==",x,r,flush=True)
