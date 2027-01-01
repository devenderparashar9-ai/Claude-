import cv2,numpy as np
def rd(x):
  c=cv2.VideoCapture(x+".mp4");o=[]
  while 1:
    k,f=c.read()
    if not k:return o
    o.append(f)
X,Y,R=540,1100,120
V={x:rd(x) for x in "abcde"}
def est(fr):
  num=den=0
  m=np.zeros((R,R),np.uint8);cv2.circle(m,(60,60),34,1,-1)
  for f in fr[::3]:
    r=f[Y:Y+R,X:X+R];b=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA).astype(float);r=r.astype(float)
    num=num+((r-b)*(255-b)).sum(2);den=den+((255-b)**2).sum(2)
  return num/den
A={x:est(V[x]) for x in V}
for x in A:
  a=A[x];ys,xs=np.where(a>.12);print(x,"peak",a.max().round(2),"bbox",xs.min()+X if len(xs) else None,xs.max()+X if len(xs) else None,ys.min()+Y if len(ys) else None,ys.max()+Y if len(ys) else None,len(xs))
a=np.median([A[x] for x in A],0);a[a<.015]=0
yy,xx=np.mgrid[:R,:R];a[np.hypot(yy-60,xx-60)>38]=0
np.save("alpha.npy",a)
rows=[]
for x in V:
  for i in (30,110,170):
    r=V[x][i][Y:Y+R,X:X+R].astype(float);o=np.clip((r-255*a[...,None])/(1-a[...,None]),0,255)
    rows.append(np.vstack([r,o]).astype(np.uint8))
im=np.hstack(rows);cv2.imwrite("wm.png",cv2.resize(im,None,fx=1.4,fy=1.4))
cv2.imwrite("al.png",cv2.resize((a*400).clip(0,255).astype(np.uint8),None,fx=3,fy=3))
