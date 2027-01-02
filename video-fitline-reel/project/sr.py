import torch,cv2,numpy as np,subprocess,os,time,sys
from net import load
from wmfix import WM
torch.set_num_threads(4);m=load();W=WM();P=16;H=160
ff=lambda a:subprocess.Popen(["ffmpeg","-v","error"]+a,stdout=subprocess.PIPE)
g=np.frombuffer(ff("-i src.mp4 -vf scale=180:320,format=gray -f rawvideo -".split()).communicate()[0],np.uint8).reshape(-1,320,180).astype(np.float32)
d=np.r_[9,np.abs(np.diff(g,axis=0)).mean((1,2))]
def up(f):
  x=torch.from_numpy(f[:,:,::-1].copy()).permute(2,0,1)[None].float()/255
  x=torch.nn.functional.pad(x,(0,0,P,P),mode="reflect");o=[]
  with torch.inference_mode(),torch.autocast("cpu",torch.bfloat16):
    for y in range(0,1280,H):
      o.append(m(x[:,:,y:y+H+2*P].contiguous(memory_format=torch.channels_last))[:,:,P*4:(P+H)*4].float())
  o=(torch.cat(o,2)[0].clamp(0,1).permute(1,2,0).numpy()[:,:,::-1]*255).round().astype(np.uint8)
  o=cv2.resize(o,(1080,1920),interpolation=cv2.INTER_AREA);l=cv2.resize(f,(1080,1920),interpolation=cv2.INTER_LANCZOS4)
  return cv2.addWeighted(o,.85,l,.15,0)
if __name__=="__main__":
  p=ff("-i src.mp4 -f rawvideo -pix_fmt bgr24 -".split());last=None;t=time.time()
  for i in range(1800):
    f=np.frombuffer(p.stdout.read(1280*720*3),np.uint8).reshape(1280,720,3).copy()
    s=i//150;fn=f"seg/{s:02d}.mkv"
    if os.path.exists(fn):last=None;continue
    if i%150==0:
      e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv","-c:v","libx264","-preset","ultrafast","-crf","6","-pix_fmt","yuv420p","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-f","matroska",fn+".tmp"],stdin=subprocess.PIPE)
    if last is None or d[i]>=.15:last=up(W(f))
    e.stdin.write(last.tobytes())
    if i%150==149:e.stdin.close();e.wait();os.rename(fn+".tmp",fn);print(s,time.time()-t,flush=True)
