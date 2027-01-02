import numpy as np,cv2
X,Y,S=632,1193,80
class WM:
  def __init__(s):
    z=np.load("wm.npz");s.m,s.k,s.mask=z["m"],z["k"],z["mask"]
    s.a=cv2.GaussianBlur((cv2.dilate(s.mask,np.ones((3,3),np.uint8))>0).astype(np.float32),(3,3),0)[...,None]
  def patch(s,p):
    inp=cv2.inpaint(p,s.mask,4,cv2.INPAINT_TELEA)
    pc=cv2.cvtColor(p,cv2.COLOR_BGR2YCrCb).astype(np.float32);ic=cv2.cvtColor(inp,cv2.COLOR_BGR2YCrCb).astype(np.float32)
    r=(pc-s.k)/s.m; r=np.clip(r,0,255).astype(np.float32)
    r=np.dstack([cv2.GaussianBlur(cv2.medianBlur(r[...,c],5),(5,5),0) for c in range(3)])
    d=cv2.GaussianBlur(np.abs(r[...,0]-ic[...,0]),(7,7),0)
    w=np.clip((d-6)/10,0,1)[...,None]
    o=ic*(1-w)+r*w
    o=pc*(1-s.a)+o*s.a
    return cv2.cvtColor(np.clip(o,0,255).astype(np.uint8),cv2.COLOR_YCrCb2BGR)
  def __call__(s,f):
    f[Y:Y+S,X:X+S]=s.patch(f[Y:Y+S,X:X+S].copy());return f
