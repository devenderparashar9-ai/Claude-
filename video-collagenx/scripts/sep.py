import wave,numpy as np,torch
from demucs.pretrained import get_model
from demucs.apply import apply_model
torch.set_num_threads(4)
m=get_model("htdemucs"); print(m.sources)
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).T.astype(np.float32)/32768
def wr(f,a):
  w=wave.open(f,"wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(44100);w.writeframes((np.clip(a,-1,1).T*32767).astype(np.int16).tobytes())
for x in "abcde":
  a=torch.tensor(rd(f"f_{x}.wav")); r=a.mean(0); mu,sd=r.mean(),r.std()+1e-8
  o=apply_model(m,((a-mu)/sd)[None],shifts=1)[0]*sd+mu
  v=o[m.sources.index("vocals")].numpy(); wr(f"v_{x}.wav",v); wr(f"n_{x}.wav",a.numpy()-v)
  n=a.numpy()-v; h=22050
  print(x,"voice/rest dB per 0.5s",[(round(20*np.log10(v[:,i:i+h].std()+1e-6)),round(20*np.log10(n[:,i:i+h].std()+1e-6))) for i in range(0,v.shape[1]-h//2,h)],flush=True)
