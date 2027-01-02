import numpy as np,subprocess
from cap import OUT
R=48000;x=np.zeros(R*60);rng=np.random.default_rng(1)
def add(t,s,g):
  i=int(t*R);s=s[:len(x)-i];x[i:i+len(s)]+=s*g
def whoosh(d=.5):
  n=int(d*R);w=np.fft.rfft(rng.standard_normal(n));t=np.linspace(0,1,n);o=np.zeros(n);fr=np.fft.rfftfreq(n,1/R)
  for j in range(8):
    fc=400*2**(j*.55);b=np.fft.irfft(w*np.exp(-(np.log2((fr+1)/fc)/.5)**2),n);b/=np.abs(b).max();o+=b*np.exp(-((t-.2-.06*j)/.13)**2)
  return o/np.abs(o).max()
def pop():
  t=np.arange(int(.09*R))/R;return np.sin(2*np.pi*(700*t-2600*t*t))*np.exp(-t*45)*np.minimum(1,t*800)
def ding():
  t=np.arange(int(1.3*R))/R;return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*k) for f,a,k in((1318,.5,4),(1976,.35,5),(2637,.2,7)))*np.minimum(1,t*500)
def boom():
  t=np.arange(int(.6*R))/R;return np.sin(2*np.pi*(95*t-45*t*t))*np.exp(-t*7)*np.minimum(1,t*300)
for c in(10,20,30,40,50):add(c-.2,whoosh(),.20)
for c in(10.933,12,13.467,15,16.5,17.767,36.667,45.167):add(c-.14,whoosh(.32),.10)
add(.15,pop(),.16);add(.55,boom(),.35);add(40.9,ding(),.12);add(45.17,boom(),.28)
for p in OUT:
  for w in p["L"]:
    pass
from cap import P
for ws in P:
  for w,a,b,k in ws:
    if k and w.strip(",") in("Energy","थकान","Like","Subscribe","Save","Follow","Order","Link","सात","Vitamins"):add(a-.02,pop(),.11)
(np.clip(x,-1,1)*32767).astype(np.int16).tofile("sfx.raw")
subprocess.run('ffmpeg -v error -y -i src.mp4 -f s16le -ar 48000 -ac 1 -i sfx.raw -filter_complex "[0:a]aresample=48000,highpass=f=60,equalizer=f=3200:t=q:w=1.2:g=1.5[v];[1:a]pan=stereo|c0=c0|c1=c0[s];[v][s]amix=2:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000[o]" -map "[o]" -c:a aac -b:a 256k audio.m4a',shell=True,check=True)
