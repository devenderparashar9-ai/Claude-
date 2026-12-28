"""All chosen takes -> out/voiceover.mp3 (listening copy). PICK overrides the default seed 5."""
import os,subprocess,numpy as np,librosa,soundfile as sf
PICK={10:90,25:90,35:90};src=open("../build.py").read();exec(src[src.index("def tight"):src.index('os.makedirs("out"')])
R=48000;out=[];t=0
for n in range(1,44):
    f=f"../audio/v{n}_5.wav" if n<5 else f"audio/v{n}_{PICK.get(n,5)}.wav"
    x,r=librosa.load(f,sr=R);x=tight(x,r);x=x*.085/np.sqrt(np.mean(x[np.abs(x)>.01]**2));out+=[x,np.zeros(int(.5*R))];t+=len(x)/R+.5
sf.write("out/voice.wav",np.concatenate(out),R)
subprocess.run("ffmpeg -v error -y -i out/voice.wav -af loudnorm=I=-15:TP=-1.5 -ar 48000 -b:a 192k out/voiceover.mp3",shell=True,check=True);print(round(t,1))
