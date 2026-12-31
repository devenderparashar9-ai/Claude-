# python asr.py file[:start:end] ...  -> prints what the ASR hears
import sys,soundfile as sf,librosa
from faster_whisper import WhisperModel
M=WhisperModel('small',device='cpu',compute_type='int8',cpu_threads=2)
for a in sys.argv[1:]:
    p=a.split(':'); x,sr=sf.read(p[0]); x=x if len(p)<2 else x[int(float(p[1])*sr):int(float(p[2])*sr)]
    y=librosa.resample(x.astype('float32'),orig_sr=sr,target_sr=16000); print(a,round(len(x)/sr,1),''.join(s.text for s in M.transcribe(y,language='hi',beam_size=3,condition_on_previous_text=False,initial_prompt='गुड्डू, बबलू, जीन्स, न्यूयॉर्क, राहगीर, ढाई सौ, गल्ला।')[0]),flush=True)
