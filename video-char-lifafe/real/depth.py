"""photo se gehraai: python depth.py image.png depth.npy"""
import sys
import torch,numpy as np,cv2
from PIL import Image
from transformers import AutoImageProcessor,AutoModelForDepthEstimation
torch.set_num_threads(3)
p="depth-anything/Depth-Anything-V2-Small-hf"
im=Image.open(sys.argv[1]).convert("RGB")
P=AutoImageProcessor.from_pretrained(p);m=AutoModelForDepthEstimation.from_pretrained(p)
x=P(images=im,return_tensors="pt",size={"height":770,"width":1372})
with torch.no_grad(): d=m(**x).predicted_depth[0].numpy()
d=(d-d.min())/(d.max()-d.min());d=cv2.resize(d,im.size,interpolation=cv2.INTER_CUBIC);np.save(sys.argv[2],d)
