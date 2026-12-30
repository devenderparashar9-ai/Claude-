# second listen of chosen lines without a prompt: python recheck.py 3 10 14
import sys,soundfile as sf,librosa
from faster_whisper import WhisperModel
from parse2 import segs
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2); S={s['i']:s for s in segs()}
for n in map(int,sys.argv[1:]):
    x,sr=sf.read(f'raw/{n:03d}.wav'); y=librosa.resample(x.astype('float32'),orig_sr=sr,target_sr=16000)
    print(n,round(len(x)/sr,1),S[n]['say'],'\n  >',' '.join(g.text for g in M.transcribe(y,language='hi',beam_size=5)[0]),flush=True)
