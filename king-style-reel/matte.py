import numpy as np,time,cv2
from rembg import new_session,remove
a=np.load('flow.npy',mmap_mode='r');s=new_session('u2net_human_seg')
import os;os.makedirs('mt',exist_ok=True)
# source ranges needing cut-outs (seconds)
R=[(22,22.6),(8.2,8.9),(15,15.6),(26.1,28.99)]
t=time.time()
for x,y in R:
  for i in range(int(x*24),min(len(a),int(y*24)+2)):
    if (y-x)>2 and i%2: continue
    m=remove(a[i][:,:,::-1].copy(),session=s,only_mask=True);cv2.imwrite(f'mt/{i}.png',m)
print('done',time.time()-t)
