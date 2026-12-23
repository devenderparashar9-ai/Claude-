import os,sys,time,torch,soundfile as sf,random
sys.path.insert(0,'.'); from parse import segs
torch.set_num_threads(4)
from voxcpm import VoxCPM
m=VoxCPM.from_pretrained("../tts/vox",load_denoiser=False,optimize=False); sr=m.tts_model.sample_rate
ST=dict(hook="curious, suspenseful storytelling, controlled excitement",explain="calm, clear, conversational explaining, unhurried",case="serious analytical documentary tone, engaged",tension="grave, tense, concerned tone, slower",close="thoughtful, confident, warm, reflective")
only=[int(x) for x in sys.argv[1:]]
for s in segs():
    f=f"raw/{s['i']:03d}.wav"
    if (only and s['i'] not in only) or (not only and os.path.exists(f)): continue
    torch.manual_seed(1000+s['i']+(random.randint(1,9999) if only else 0)); t=time.time()
    w=m.generate(text=f"({ST[s['st']]}){s['say']}",reference_wav_path="../tts/test/d0s0.wav",cfg_value=2.0,inference_timesteps=10)
    sf.write(f,w,sr); print('SEG',s['i'],round(len(w)/sr,1),round(time.time()-t),len(s['say'].split()),flush=True)
