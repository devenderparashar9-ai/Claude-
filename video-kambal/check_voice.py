import glob,librosa
from faster_whisper import WhisperModel
m=WhisperModel("medium",compute_type="int8",cpu_threads=2)
for f in sorted(glob.glob("audio/v*.wav")):print(f,"".join(s.text for s in m.transcribe(librosa.load(f,sr=16000)[0],language="hi")[0]),flush=True)
