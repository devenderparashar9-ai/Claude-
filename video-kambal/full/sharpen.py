"""Upscale the 360p Flow clips to 1080p with Real-ESRGAN general-x4v3 on the CPU (OpenVINO).
python sharpen.py <clips folder> <weights folder> <out folder>"""
import sys,os,glob,json,subprocess,time,numpy as np,torch,torch.nn as nn,torch.nn.functional as F,openvino as ov,cv2
SRC,W,OUT=sys.argv[1:4];os.makedirs(OUT,exist_ok=True)
class Net(nn.Module):
    def __init__(s):
        super().__init__();s.body=nn.ModuleList([nn.Conv2d(3,64,3,1,1),nn.PReLU(64)])
        for _ in range(32):s.body.extend([nn.Conv2d(64,64,3,1,1),nn.PReLU(64)])
        s.body.append(nn.Conv2d(64,48,3,1,1));s.up=nn.PixelShuffle(4)
    def forward(s,x):
        o=x
        for l in s.body:o=l(o)
        return s.up(o)+F.interpolate(x,scale_factor=4,mode="nearest")
a,b=(torch.load(f"{W}/realesr-general{k}-x4v3.pth",map_location="cpu",weights_only=True)["params"] for k in("","-wdn"))
m=Net().eval();m.load_state_dict({k:(a[k]+b[k])/2 for k in a})
c=ov.Core().compile_model(ov.convert_model(m,example_input=torch.zeros(1,3,360,640),input=[1,3,360,640]),"CPU",{"PERFORMANCE_HINT":"THROUGHPUT"})
q=ov.AsyncInferQueue(c);res={}
def done(r,i):res[i]=(np.clip(r.get_output_tensor().data[0],0,1)*255).astype(np.uint8).transpose(1,2,0)
q.set_callback(done)
for v in json.load(open(os.path.dirname(os.path.abspath(__file__))+"/clips.json")).values():
    o=f"{OUT}/{v}.mp4"
    if os.path.exists(o):continue
    t=time.time();r=np.frombuffer(subprocess.run(["ffmpeg","-v","error","-i",glob.glob(f"{SRC}/{v}*")[0],"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True,check=True).stdout,np.uint8).reshape(-1,360,640,3)
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s","1920x1080","-r","24","-i","-","-c:v","libx264","-preset","veryfast","-crf","12","-pix_fmt","yuv420p","-f","mp4",o+".part"],stdin=subprocess.PIPE)
    for k in range(0,len(r),16):
        n=min(16,len(r)-k)
        for i in range(k,k+n):q.start_async({0:r[i:i+1].transpose(0,3,1,2).astype(np.float32)/255},i)
        q.wait_all()
        for i in range(k,k+n):
            hi=cv2.resize(res.pop(i),(1920,1080),interpolation=cv2.INTER_AREA);lo=cv2.resize(r[i],(1920,1080),interpolation=cv2.INTER_LANCZOS4)
            e.stdin.write(cv2.addWeighted(hi,.8,lo,.2,0).tobytes())          # keep a little of the real skin texture
    e.stdin.close();assert e.wait()==0;os.rename(o+".part",o);print(v,len(r),round(time.time()-t),flush=True)
print("DONE")
