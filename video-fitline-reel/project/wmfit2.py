import numpy as np,cv2,subprocess
X,Y,S=632,1193,80
raw=subprocess.run(["ffmpeg","-v","error","-i","src.mp4","-vf",f"crop={S}:{S}:{X}:{Y}:exact=1","-f","rawvideo","-pix_fmt","bgr24","-"],capture_output=True).stdout
f=np.frombuffer(raw,np.uint8).reshape(-1,S,S,3)
yy,xx=np.mgrid[:S,:S]
mask=np.zeros((S,S),np.uint8);h=cv2.resize(cv2.imread("h.png",0),(S,S),interpolation=cv2.INTER_AREA)
mask[h>8]=255;mask=cv2.dilate(mask,np.ones((3,3),np.uint8),iterations=2)
inp=np.stack([cv2.inpaint(a,mask,4,cv2.INPAINT_TELEA) for a in f]).astype(np.float32);F=f.astype(np.float32)
inp=np.stack([cv2.cvtColor(a.astype(np.uint8),cv2.COLOR_BGR2YCrCb) for a in inp]).astype(np.float32);F=np.stack([cv2.cvtColor(a,cv2.COLOR_BGR2YCrCb) for a in f]).astype(np.float32)
m=np.ones((S,S,3),np.float32);k=np.zeros((S,S,3),np.float32)
for y,x in zip(*np.where(mask>0)):
  for c in range(3):
   b=inp[:,y,x,c];p=F[:,y,x,c];w=np.ones_like(b)
   for _ in range(8):
    M=np.polyfit(b,p,1,w=np.sqrt(w));r=np.abs(p-np.polyval(M,b));w=1/(1+(r/4)**2)
   m[y,x,c]=min(M[0],1);k[y,x,c]=M[1]
print(m.min(),k.max(),k[40,40],m[40,40])
al=1-m
np.savez("wm.npz",m=m,k=k,mask=mask)
from wmfix import WM
W=WM()
idx=[int(t*30) for t in (0.5,5,11,14,17,22,30,32,42,47,52,58,10.5,11.5,13,16,18,58.5)]
cv2.imwrite("wmfix.png",np.vstack([np.hstack([cv2.resize(W.patch(f[i].copy()),(320,320),interpolation=cv2.INTER_CUBIC) for i in idx[j:j+6]]) for j in(0,6,12)]))
