import subprocess,numpy as np
p=subprocess.run("ffmpeg -v error -i flow.mp4 -f rawvideo -pix_fmt bgr24 -",shell=True,capture_output=True).stdout
a=np.frombuffer(p,np.uint8).reshape(-1,1280,720,3);np.save('flow.npy',a);print(a.shape)
