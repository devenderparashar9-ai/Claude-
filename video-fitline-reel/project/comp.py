import sys,subprocess,numpy as np,cv2
from cap import draw
cv2.setNumThreads(1)
CUT=[0,1,10,10.933,12,13.467,15,16.5,17.767,20,30,36.667,40,45.167,50,60]
SEC=[10,20,30,40,50]
PUNCH=[(8.0,10,1.08),(23.0,24.6,1.07),(26.7,30,1.07),(38.1,40,1.06),(42.9,45.167,1.07)]
def zoom(t):
  i=max(j for j,c in enumerate(CUT) if c<=t+1e-6);a,b=CUT[i],CUT[i+1]
  u=(t-a)/(b-a);z=1+(.02 if a>=50 else .035)*(u if i%2==0 else 1-u)
  for p,q,k in PUNCH:
    if p<=t<q:z*=1+(k-1)*min(1,(t-p)/.13)
  d=t-a
  if a>0 and d<.2:z*=1+(.16 if a in SEC else .07)*(1-d/.2)**2
  return z,a,d
def lut(g,c):
  x=np.arange(256)/255.;x=x**(1/g);s=x+c*np.sin(2*np.pi*(x-.5))/(2*np.pi)*1. if 0 else x-c*np.sin(2*np.pi*x)/(2*np.pi)
  return np.clip(s*255,0,255).astype(np.uint8)
def grade(f,t):
  g,c,s=(1.17,.16,1.12) if 20<=t<30 else (1.10,.18,1.10) if 10<=t<20 else (1.03,.12,1.05) if 45.1<t<50 else (1.09,.16,1.07)
  y=cv2.cvtColor(f,cv2.COLOR_BGR2YCrCb);Y=y[...,0]
  b=cv2.GaussianBlur(Y,(0,0),1.6);Y=cv2.addWeighted(Y,1.45,b,-.45,0)           # fine sharpness
  b=cv2.resize(cv2.GaussianBlur(cv2.resize(Y,(270,480),interpolation=3),(0,0),9),(1080,1920));Y=cv2.addWeighted(Y,1.10,b,-.10,0) # local contrast
  y[...,0]=cv2.LUT(Y,lut(g,c));l=np.clip((np.arange(256)-128.)*s+128,0,255).astype(np.uint8)
  y[...,1]=cv2.LUT(y[...,1],l);y[...,2]=cv2.LUT(y[...,2],l);return cv2.cvtColor(y,cv2.COLOR_YCrCb2BGR)
def frame(f,t):
  z,a,d=zoom(t);f=grade(f,t)
  ay=.38 if not(45.1<t<50) else .5
  M=np.float32([[z,0,540*(1-z)],[0,z,1920*ay*(1-z)]]);f=cv2.warpAffine(f,M,(1080,1920),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
  if a in SEC and d<.17:
    k=int(46*(1-d/.17));
    if k>2:f=cv2.blur(f,(1,k))
    f=cv2.addWeighted(f,1,np.full_like(f,255),.28*(1-d/.17),0)
  draw(f,t);return f
if __name__=="__main__":
  s=int(sys.argv[1]);p=subprocess.Popen(["ffmpeg","-v","error","-i",f"seg/{s:02d}.mkv","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=subprocess.PIPE)
  e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1080x1920","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","fast","-crf","15","-profile:v","high","-g","30","-threads","2","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"out/{s:02d}.mp4"],stdin=subprocess.PIPE)
  for i in range(150):
    b=p.stdout.read(1080*1920*3);assert len(b)==1080*1920*3
    e.stdin.write(frame(np.frombuffer(b,np.uint8).reshape(1920,1080,3).copy(),s*5+i/30).tobytes())
  e.stdin.close();sys.exit(e.wait())
