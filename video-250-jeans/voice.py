# joins takes into the master narration
import json,subprocess,numpy as np,soundfile as sf
P=json.load(open('plan.json'));SR=48000; out=np.zeros(int(P['total']*SR)+1); lv={}
def rms(x):
    f=x[:len(x)//4800*4800].reshape(-1,4800); r=np.sqrt((f**2).mean(1)); return 20*np.log10(np.sqrt((r[r>r.max()*.1]**2).mean()))
X={}
for i in P['st']:
    try: x,_=sf.read(f'trim/{int(i):03d}.wav')
    except Exception: continue
    X[i]=x; lv[i]=rms(x)
med=float(np.median(list(lv.values())))
for i,x in X.items():
    g=np.clip(med-lv[i],-6,6)*.85; a=int(P['st'][i]*SR); out[a:a+len(x)]+=x*10**(g/20)
out*=.5/np.abs(out).max(); sf.write('audio/voice_raw.wav',out,SR,subtype='PCM_24')
subprocess.run(['ffmpeg','-v','error','-y','-i','audio/voice_raw.wav','-af','highpass=f=70,equalizer=f=230:t=q:w=1:g=-1.5,equalizer=f=3200:t=q:w=1:g=1.5,equalizer=f=9500:t=q:w=0.8:g=1,acompressor=threshold=-24dB:ratio=2.2:attack=15:release=180:knee=6,deesser=i=0.25:m=0.5:f=0.5','-ar','48000','-ac','1','-c:a','pcm_s24le','audio/voice.wav'],check=True)
print('level spread dB',round(max(lv.values())-min(lv.values()),1),'n',len(X))
