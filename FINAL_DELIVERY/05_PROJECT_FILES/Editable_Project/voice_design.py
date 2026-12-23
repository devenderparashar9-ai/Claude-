import time,soundfile as sf,torch,sys
torch.set_num_threads(4)
from voxcpm import VoxCPM
t=time.time(); m=VoxCPM.from_pretrained("vox",load_denoiser=False,optimize=False); print('load',time.time()-t,flush=True)
sr=m.tts_model.sample_rate
T="कल्पना कीजिए, दो व्यापारी हैं। पहला व्यापारी अपनी दुकान पर सौ रुपये का सामान बेचता है, और उसे बीस रुपये बच जाते हैं। दूसरा व्यापारी सौ रुपये का सामान बेचता है, और उसके पास मुश्किल से चार रुपये बचते हैं।"
D=["A mature Indian man in his forties, deep warm resonant voice, calm and confident Hindi documentary narrator, conversational storytelling, natural pauses",
"Middle-aged Indian male narrator, slightly deep husky voice, intimate and curious, speaking slowly like telling a fascinating story to a friend"]
for i,d in enumerate(D):
  for s in range(2):
    torch.manual_seed(10*i+s); t=time.time()
    w=m.generate(text=f"({d}){T}",cfg_value=2.0,inference_timesteps=10)
    sf.write(f"test/d{i}s{s}.wav",w,sr); print(i,s,'dur',len(w)/sr,'took',time.time()-t,flush=True)
