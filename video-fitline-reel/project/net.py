import torch,torch.nn as nn,torch.nn.functional as F
class N(nn.Module):
  def __init__(s,n=32,f=64):
    super().__init__(); b=[nn.Conv2d(3,f,3,1,1),nn.PReLU(f)]
    for _ in range(n): b+=[nn.Conv2d(f,f,3,1,1),nn.PReLU(f)]
    b+=[nn.Conv2d(f,48,3,1,1)]; s.body=nn.ModuleList(b); s.u=nn.PixelShuffle(4)
  def forward(s,x):
    o=x
    for l in s.body:o=l(o)
    return s.u(o)+F.interpolate(x,scale_factor=4,mode="nearest")
def load(dn=0.3):
  a=torch.load("up/realesr-general-x4v3.pth",map_location="cpu",weights_only=True)["params"]
  b=torch.load("up/realesr-general-wdn-x4v3.pth",map_location="cpu",weights_only=True)["params"]
  m=N();m.load_state_dict({k:a[k]*dn+b[k]*(1-dn) for k in a});return m.eval().to(memory_format=torch.channels_last)
