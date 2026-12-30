import cv2,numpy as np,subprocess,sys,math
from functools import lru_cache
cv2.setNumThreads(1)
W,H,FPS,DUR=1080,1920,24,28.92
A=np.load('flow.npy',mmap_mode='r');N=int(DUR*FPS)
BEATS=[.07,.58,1.42,2.3,2.88,3.46,4.09,4.69,5.22,5.78,6.34,6.94,7.45,7.96,8.48,9.01,9.64,10.19,10.75,11.31,11.87,12.42,12.98,13.56,14.09,14.65,15.21,15.77,16.32,16.88,17.44,18,18.53,19.09,19.64,20.22,20.78,21.32,21.87,22.43,22.99,23.55,24.1,24.64,25.19,25.7]
def pulse(t,k=.13):
    d=[t-b for b in BEATS if b<=t+.02]
    return math.exp(-max(d[-1],0)/k) if d else 0
ease=lambda x:(lambda x:x*x*(3-2*x))(min(max(x,0),1))
out3=lambda x:1-(1-min(max(x,0),1))**3
def cam(img,cx,cy,z,rot=0,dx=0,dy=0):
    # cover-fit then zoom about (cx,cy); clamped so no empty edge when rot==0
    s=1.5*z
    if rot==0:
        hw,hh=.5/z,.5/z; cx=min(max(cx,hw),1-hw);cy=min(max(cy,hh),1-hh)
    M=cv2.getRotationMatrix2D((cx*720,cy*1280),rot,s)
    M[0,2]+=W/2-cx*720+dx;M[1,2]+=H/2-cy*1280+dy
    return cv2.warpAffine(img,M,(W,H),flags=cv2.INTER_LANCZOS4 if img.ndim==3 else cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
def sharp(f):
    b=cv2.GaussianBlur(f,(0,0),1.6);return cv2.addWeighted(f,1.45,b,-.45,0)
def lum(f): return cv2.cvtColor(f,cv2.COLOR_BGR2GRAY).astype(np.float32)/255
def grade(f,g):
    x=f.astype(np.float32)/255
    l=(x@np.array([.114,.587,.299],np.float32))[...,None]
    def mix(sh,hi,a,sat=1.,con=1.,gain=1.):
        y=l+(x-l)*sat
        tint=np.array(sh,np.float32)*(1-l)+np.array(hi,np.float32)*l
        y=y*(1-a)+(l*tint*1.15)*a
        y=(y-.42)*con+.42
        y=np.clip(y,0,None)**(.80 if g in('cool','fire','teal') else .88)
        return np.where(y>.7,.7+.3*(1-np.exp(-(y-.7)/.3*.9)),y)
    if g=='clean': y=mix((1,1,1),(1,1,1),0,1.08,1.12,1.06)
    elif g=='fire': y=mix((.12,.32,.75),(.35,.8,1.25),.62,1.1,1.18,1.22)
    elif g=='teal': y=mix((.85,.75,.35),(1.1,1.05,.8),.68,1,1.15,1.15)
    elif g=='gold': y=mix((.45,.55,.7),(.7,1.,1.2),.5,1,1.15,1.2)
    elif g=='cool': y=mix((1.,.7,.5),(1.1,1.,.95),.5,1.05,1.15,1.2)
    elif g=='red': y=np.concatenate([l*.05,l*.03,np.clip(l*1.25-.02,0,.88)],2)
    elif g=='bw': y=np.repeat((l-.4)*1.1+.5,3,2)
    elif g=='white': y=mix((1,.8,.55),(1.1,1.05,1),.6,.8,1.05,1.0);y=1-(1-np.clip(y,0,1))**2.0
    else: y=x
    return (np.clip(y,0,1)*255).astype(np.uint8)
def redblock(f,x,y,w,h,k=1.):
    x0,y0,x1,y1=[int(v) for v in (max(x,0),max(y,0),min(x+w,W),min(y+h,H))]
    if x1<=x0 or y1<=y0:return
    r=f[y0:y1,x0:x1];l=lum(r)
    f[y0:y1,x0:x1]=np.dstack([l*18,l*8,np.clip(95+l*140,0,225)*k]).astype(np.uint8)
def grid(f,t):
    ov=f.copy()
    for x in (int(W*.39+12*t%20),int(W*.985)): cv2.line(ov,(x,0),(x,H),(15,15,15),2)
    for y in (int(H*.04),int(H*.33),int(H*.62),int(H*.91)): cv2.line(ov,(0,y),(W,y),(15,15,15),2)
    cv2.addWeighted(ov,.55,f,.45,0,f)
def leak(f,t0,t):
    d=t-t0
    a=math.exp(-(d/.2)**2) if d<0 else math.exp(-(d/.28)**2)
    if a<.02:return f
    yy,xx=np.mgrid[0:H,0:W].astype(np.float32)
    cx=W*(1.1-.9*(d+.3));g=np.exp(-(((xx-cx)/900)**2+((yy-1500)/1300)**2))*a*1.5
    c=np.dstack([g*.55,g*.72,g*1.05]);x=f/255.
    return (np.clip(1-(1-x)*(1-np.clip(c,0,1)),0,1)*255).astype(np.uint8)
rng=np.random.default_rng(4);EM=rng.random((90,6))
def embers(f,t):
    g=np.zeros_like(f)
    for a,b,c,d,e,q in EM:
        y=((b-t*(.25+.5*c))%1)*H;x=((a+.05*math.sin(t*5+q*9)+t*.12*(d-.4))%1)*W
        r=int(2+7*e**3);cv2.line(g,(int(x),int(y)),(int(x+3),int(y+r*3)),(40,150,255),r,cv2.LINE_AA)
    g=cv2.add(g,cv2.GaussianBlur(g,(0,0),9));return cv2.add(f,g)
def glow(f,k=.08):
    s=cv2.resize(f,(270,480),interpolation=cv2.INTER_AREA);s=cv2.GaussianBlur(np.where(s>150,s,0).astype(np.uint8),(0,0),12)
    return cv2.addWeighted(f,1,cv2.resize(s,(W,H)),k,0)
def rgbsplit(f,k):
    k=int(k)
    if k<1:return f
    o=f.copy();o[:,k:,2]=f[:,:-k,2];o[:,:-k,0]=f[:,k:,0];return o
# source-time map: list of (local 0..1, src sec)
def smap(pts,u):
    xs=[p[0] for p in pts];ys=[p[1] for p in pts];return float(np.interp(u,xs,ys))
# start,end,src points,(cx,cy,z0,z1),rot0,rot1,grade,fx
S=[
(0,1.36,[(0,7.0),(1,8.35)],(.5,.36,1.25,1.42),0,0,'fire','A E'),
(1.36,2.24,[(0,14.1),(1,15.2)],(.62,.42,1.5,1.62),0,0,'clean','A'),
(2.24,2.36,[(0,25),(1,25.2)],(.5,.5,1.03,1.03),0,0,'cool','A'),
(2.36,2.46,[(0,12.4),(1,12.6)],(.5,.5,1.03,1.05),0,0,'clean','A'),
(2.46,2.80,None,None,0,0,None,'K'),
(2.80,3.42,[(0,21.2),(1,22.0)],(.5,.45,1.1,1.16),0,0,'teal','B'),
(3.42,4.28,[(0,8.75),(.45,9.7),(.7,9.25),(1,9.75)],(.5,.36,1.75,1.9),-4,2,'clean','B'),
(4.28,5.32,[(0,4.0),(1,5.6)],(.5,.36,1.2,1.32),-6,-3,'gold','B'),
(5.32,6.26,[(0,24.0),(1,25.1)],(.45,.36,1.4,1.5),0,0,'teal','B'),
(6.26,8.20,[(0,10.6),(.35,11.4),(1,12.9)],(.5,.36,1.45,1.6),0,0,'clean','C M'),
(8.20,9.02,[(0,15.3),(1,16.2)],(.6,.42,1.25,1.33),0,0,'cool','D L'),
(9.02,9.50,[(0,7.2),(1,7.9)],(.5,.33,1.03,1.7),0,0,'gold','L'),
(9.50,10.70,[(0,13.0),(1,13.95)],(.5,.27,2.0,2.2),0,0,'cool',''),
(10.70,12.78,[(0,8.7),(.14,9.4),(.26,9.9),(.40,9.2),(.54,9.9),(.68,9.25),(.82,10.2),(1,11.2)],(.5,.34,2.15,1.7),7,-5,'cool','Z'),
(12.78,13.38,[(0,2.0),(1,3.0)],(.47,.25,1.9,2.0),0,0,'clean',''),
(13.38,13.78,[(0,25.5),(1,26.2)],(.42,.33,1.9,2.0),0,0,'cool',''),
(13.78,14.62,[(0,22.4),(1,23.3)],(.45,.34,1.3,1.36),0,0,'clean','P1'),
(14.62,15.24,[(0,9.3),(1,10.4)],(.5,.30,1.35,1.4),0,0,'clean','P2'),
(15.24,15.80,[(0,17.0),(1,17.9)],(.5,.45,1.1,1.16),0,0,'cool',''),
(15.80,16.26,[(0,11.0),(1,11.9)],(.5,.27,2.1,2.2),0,0,'gold',''),
(16.26,16.58,[(0,5.0),(1,5.5)],(.48,.4,1.1,1.2),0,0,'gold',''),
(16.58,17.28,[(0,24.4),(1,25.4)],(.40,.30,2.2,2.35),0,0,'cool',''),
(17.28,18.0,[(0,16.0),(1,16.9)],(.58,.42,1.12,1.2),0,0,'red','S'),
(18.0,18.50,[(0,20.1),(1,20.6)],(.33,.49,2.6,3.3),0,0,'clean',''),
(18.50,18.86,[(0,0.6),(1,1.3)],(.48,.35,1.5,1.6),-6,-24,'white',''),
(18.86,19.0,None,None,0,0,None,'K'),
(19.0,19.28,[(0,18.0),(1,18.4)],(.5,.45,1.2,1.3),5,2,'teal','S'),
(19.28,19.50,[(0,8.8),(1,9.2)],(.5,.3,2.2,2.3),0,0,'fire','E S'),
(19.50,20.12,[(0,9.2),(1,10.7)],(.5,.45,1.1,1.2),0,0,'fire','E S'),
(20.12,20.30,[(0,14.6),(1,14.9)],(.62,.42,1.4,1.5),0,0,'fire','E S'),
(20.30,20.80,[(0,12.8),(1,13.9)],(.5,.42,1.35,1.55),0,0,'fire','E S'),
(20.80,21.30,[(0,22.0),(1,22.5)],(.5,.45,1.08,1.12),0,0,'gold','BW'),
(21.30,21.88,[(0,8.2),(1,8.8)],(.5,.42,1.3,1.36),0,0,'clean','BW'),
(21.88,22.42,[(0,15.0),(1,15.5)],(.6,.45,1.12,1.18),0,0,'clean','BW'),
(22.42,22.86,[(0,3.0),(1,4.2)],(.48,.3,1.6,1.3),0,0,'gold','G S'),
(22.86,23.38,[(0,10.8),(1,12.2)],(.5,.4,1.25,1.4),0,0,'teal','S'),
(23.38,23.92,[(0,9.9),(.5,9.2),(1,9.9)],(.5,.34,1.8,1.95),4,-3,'gold','S'),
(23.92,24.38,[(0,17.5),(1,18.2)],(.5,.45,1.15,1.35),0,0,'white','G'),
(24.38,26.16,[(0,18.3),(1,20.0)],(.48,.47,1.06,1.2),0,0,'cool',''),
(26.16,26.38,[(0,6.0),(1,6.4)],(.47,.3,1.6,1.9),0,0,'gold','G'),
(26.38,28.93,[(0,26.2),(1,28.7)],(.5,.5,1.05,1.12),0,0,'clean','F'),
]
def src(ts):return np.asarray(A[min(max(int(round(ts*24)),0),695)])
def matte(ts):
    i=int(round(ts*24))
    for j in (i,i-1,i+1,i-2,i+2):
        m=cv2.imread(f'mt/{j}.png',0) if __import__('os').path.exists(f'mt/{j}.png') else None
        if m is not None:return m,min(max(j,0),695)
    raise Exception(ts)
def shot(s,t):
    a,b,p,c,r0,r1,g,fx=s;u=(t-a)/(b-a);z=c[2]+(c[3]-c[2])*ease(u)+.05*pulse(t)
    z+=.12*math.exp(-(t-a)/.07)
    rot=r0+(r1-r0)*ease(u);sh=0
    dx=dy=0
    if ' S' in ' '+fx and 'S' in fx.split():dx=14*math.sin(t*61);dy=12*math.sin(t*47+1);z*=1.03
    if rot:z*=1+abs(math.sin(math.radians(rot)))*.55
    return smap(p,u),(c[0],c[1],z,rot,dx,dy)
def panel(ts,cx,cy,z,g):return grade(cam(src(ts),cx,cy,z),g)
def render(n):
    t=n/FPS+1e-4
    s=[q for q in S if q[0]<=t<q[1]][-1];a,b,p,c,_,_,g,fx=s;F=fx.split();u=(t-a)/(b-a)
    if 'K' in F:return np.zeros((H,W,3),np.uint8)
    ts,C=shot(s,t)
    if 'BW' in F or 'F' in F:
        m,j=matte(ts);im=np.asarray(A[j]);f=sharp(cam(im,*C));mm=cam(m,*C)
        mm=cv2.GaussianBlur(mm,(0,0),2).astype(np.float32)/255;mm=np.clip((mm-.25)/.6,0,1)[...,None]
        if 'BW' in F:
            bg=grade(f,'bw');q=out3((t-a)/.22)
            for k,(x,y0,w,h) in enumerate([(95,210,235,1010),(430,150,235,800),(745,430,235,1030)]):
                yy=y0+30*u*(1 if k%2 else -1);hh=h*out3(((t-a)-.03*k)/.2) if a<21 else h
                redblock(bg,x,yy,w,hh)
            f=(grade(f,g)*mm+bg*(1-mm)).astype(np.uint8)
        else:
            bg=grade(f,'cool');bg=cv2.GaussianBlur(bg,(0,0),5)
            q=out3((t-a-.55)/.5)
            redblock(bg,60,H*.10,300,H*.62*q);redblock(bg,760,H*.86-H*.6*q,250,H*.6*q)
            f=(grade(f,'clean')*mm+bg*(1-mm)).astype(np.uint8)
            v=np.clip((np.arange(H)/H-.62)/.38,0,1)[:,None,None]*.75;f=(f*(1-v)).astype(np.uint8)
    elif F and F[0] in('P1','P2'):
        f=np.zeros((H,W,3),np.uint8);slide=(1-out3((t-a)/.25))*500
        mid=sharp(cam(src(ts),*C));mid=grade(mid,g)
        o1,o2=((9.4+u,.5,.3,1.9),(15.2+u*.6,.6,.42,1.15)) if F[0]=='P1' else ((22.6+u*.6,.42,.33,1.7),(4.5+u,.48,.28,1.5))
        # shift subject into the visible wedge
        up=cam(src(o1[0]),o1[1],o1[2],o1[3]);up=grade(np.roll(up,-560,0),'red')
        dn=cam(src(o2[0]),o2[1],o2[2],o2[3]);dn=grade(np.roll(dn,620,0),'red')
        yy,xx=np.mgrid[0:H,0:W]
        l1=(700-xx*.36)-slide*.6;l2=(1500-xx*.36)+slide*.6
        f=np.where((yy<l1)[...,None],up,np.where((yy>l2)[...,None],dn,mid)).astype(np.uint8)
    else:
        f=grade(sharp(cam(src(ts),*C)),g)
        if 'M' in F and t>7.0:   # mosaic change-over to the next shot
            q=(t-7.0)/1.2
            nx=S[[x[0] for x in S].index(8.20)];nf=grade(sharp(cam(src(14.4+q*.85),nx[3][0],nx[3][1],1.25)),nx[6])
            cells=[(0,0,.39,.30,.05),(.75,.55,.25,.2,.0),(.65,.30,.35,.42,.22),(0,.91,.45,.09,.12),(.39,.0,.36,.30,.55),(0,.62,.39,.29,.5),(.39,.30,.26,.32,.62),(0,.30,.39,.32,.75),(.39,.62,.61,.29,.7),(.45,.91,.55,.09,.82),(.75,0,.25,.30,.85)]
            for x,y,w,h,d in cells:
                e=out3((q-d)/.17)
                if e<=0:continue
                x0,y0=int(x*W),int(y*H);w1,h1=int(math.ceil(w*W)*e),int(math.ceil(h*H))
                x0b=x0 if x<.5 else int((x+w)*W)-w1
                f[y0:y0+h1,x0b:x0b+w1]=nf[y0:y0+h1,x0b:x0b+w1]
    if 'E' in F:f=embers(f,t)
    if 'A' in F:
        k=t/2.4
        redblock(f,0,H*.04,W*(.39-.31*k),H*.29);redblock(f,W*.96-W*.0,H*.04,W*.06,H*.24)
        redblock(f,W*(.95-.55*k),H*.91,W*.5*min(1,k+.1),H*.09,.8);grid(f,t)
    if 'B' in F or 'C' in F:
        k=(t-2.8)/3.5;h=H*(.27-.2*min(k,1.2))
        redblock(f,0,H*(.62+.22*min(k,1.1)),W*.39,max(h,40));redblock(f,W*.965,H*(.6-.25*k),W*.04,H*(.05+.12*k));redblock(f,W*(.65-.3*k),0,W*.35,H*.04);grid(f,t)
    if 'D' in F:redblock(f,0,H*.88,W,H*.12,.75)
    if 'L' in F:f=leak(f,9.05,t)
    if 'G' in F:
        d=t-a;f=rgbsplit(f,40*math.exp(-d/.08))
        if d<.17:
            r=np.random.default_rng(n)
            for _ in range(9):
                y=int(r.integers(0,H-160));h=int(r.integers(20,150));f[y:y+h]=np.roll(f[y:y+h],int(r.integers(-220,220)),1)
    if a in(3.42,10.70,14.62,19.50,21.30,23.38) : f=rgbsplit(f,16*math.exp(-(t-a)/.06))
    if a in(1.36,6.26,10.70,19.50,24.38) and t-a<.09:f=cv2.addWeighted(f,.55,np.full_like(f,255),.45,0)
    f=glow(f)
    if t>28.55:f=(f*max(0,1-(t-28.55)/.35)).astype(np.uint8)
    return f
if __name__=='__main__':
    if sys.argv[1]=='sheet':
        T=[float(x) for x in sys.argv[2].split(',')]
        ims=[]
        for t in T:
            i=cv2.resize(render(int(t*24)),(216,384),interpolation=cv2.INTER_AREA);cv2.putText(i,str(t),(5,20),0,.6,(0,255,255),2);ims.append(i)
        while len(ims)%9:ims.append(ims[0]*0)
        cv2.imwrite(sys.argv[3],np.vstack([np.hstack(ims[k:k+9]) for k in range(0,len(ims),9)]))
    else:
        i,k=int(sys.argv[1]),int(sys.argv[2]);a,b=N*i//k,N*(i+1)//k
        e=subprocess.Popen(f"ffmpeg -v error -y -f rawvideo -pix_fmt bgr24 -s {W}x{H} -r 24 -i - -threads 1 -c:v libx264 -preset veryfast -crf 13 -pix_fmt yuv420p p{i}.mp4",shell=True,stdin=subprocess.PIPE)
        for n in range(a,b):e.stdin.write(render(n).tobytes())
        e.stdin.close();sys.exit(e.wait())
