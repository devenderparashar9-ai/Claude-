"""ek photo -> gehraai wala (2.5D) camera: aadmi aur peeche ki dukaan alag layer, saans, halka sir aur haath ka hilna.
python hero.py image.png depth.npy out_dir"""
import sys,numpy as np,cv2
W,H=1920,1080
class Hero:
    def __init__(s,img,dep):
        a=cv2.imread(img);h,w=a.shape[:2];d=np.load(dep).astype(np.float32)
        d=cv2.GaussianBlur(d,(0,0),1.2);m=np.full((h,w),cv2.GC_BGD,np.uint8);yy,xx=np.mgrid[:h,:w]
        near=(d>.56);n,l,st,_=cv2.connectedComponentsWithStats(near.astype(np.uint8));k=l[int(h*.75),int(w*.36)];core=(l==k)&(xx>w*.045)&(xx<w*.70)
        k9=np.ones((9,9),np.uint8);m[cv2.dilate(core.astype(np.uint8),k9,iterations=2)>0]=cv2.GC_PR_BGD;m[core]=cv2.GC_PR_FGD;m[cv2.erode(core.astype(np.uint8),k9,iterations=2)>0]=cv2.GC_FGD
        cv2.grabCut(a,m,None,np.zeros((1,65)),np.zeros((1,65)),4,cv2.GC_INIT_WITH_MASK);f=((m==1)|(m==3)).astype(np.uint8)
        n,l,st,_=cv2.connectedComponentsWithStats(f);f=(l==1+np.argmax(st[1:,4])).astype(np.uint8);f=cv2.morphologyEx(f,cv2.MORPH_CLOSE,k9)
        s.mask=f;big=cv2.dilate(f,np.ones((15,15),np.uint8))
        # peeche ki plate: aadmi ke kinaare bhare hue
        sm=cv2.resize(a,(w//2,h//2),interpolation=cv2.INTER_AREA);bs=cv2.resize(big,(w//2,h//2),interpolation=cv2.INTER_NEAREST);fill=cv2.resize(cv2.inpaint(sm,bs,9,cv2.INPAINT_TELEA),(w,h),interpolation=cv2.INTER_CUBIC)
        e=cv2.GaussianBlur(big.astype(np.float32),(0,0),2)[...,None];bg=a*(1-e)+fill*e
        db=cv2.inpaint((d*255).clip(0,255).astype(np.uint8),big,9,cv2.INPAINT_TELEA).astype(np.float32)/255
        df=np.where(f>0,d,0);wt=cv2.GaussianBlur(f.astype(np.float32),(0,0),14);df=np.where(f>0,d,cv2.GaussianBlur(df.astype(np.float32),(0,0),14)/np.maximum(wt,1e-3)).clip(0,1)
        up=lambda x,i=cv2.INTER_LANCZOS4:cv2.resize(x.astype(np.float32),(W,H),interpolation=i)
        sh=lambda x:(x+.55*(x-cv2.GaussianBlur(x,(0,0),1.6))).clip(0,255)
        s.fg=sh(up(a.astype(np.float32)));s.bg=sh(up(bg));s.al=cv2.GaussianBlur(up(f*1.,cv2.INTER_LINEAR),(0,0),1.5);s.al=((s.al-.32)/.5).clip(0,1)
        s.df=cv2.GaussianBlur(up(df,cv2.INTER_LINEAR),(0,0),5);s.db=cv2.GaussianBlur(up(db,cv2.INTER_LINEAR),(0,0),4)
        s.y,s.x=np.mgrid[:H,:W].astype(np.float32);s.head=0;R=np.random.default_rng(4);s.dust=R.random((46,5))
        X,Y=s.x/W,s.y/H;sg=lambda v,a,b:1/(1+np.exp(-(v-a)/b))
        s.head=1-sg(Y,.50,.022);s.chest=np.exp(-((X-.36)/.17)**2-((Y-.72)/.2)**2);s.env=sg(Y+.33*(X-.55),.835,.012)*sg(X,.475,.008)*(1-sg(X,.70,.01))
    def frame(s,t,cam,look=0,lift=0,glow=0):
        """cam=(cx,cy,zoom,px,py): kis jagah dekhna, kitna paas, camera kitna khisakna"""
        cx,cy,z,px,py=cam;px+=2.2*np.sin(t*.9)+1.2*np.sin(t*2.1+1);py+=1.6*np.sin(t*1.15+2)
        X0=(s.x-W/2)/z+cx*W;Y0=(s.y-H/2)/z+cy*H
        X0=X0.astype(np.float32);Y0=Y0.astype(np.float32);f32=np.float32
        def lay(dep,person):
            sx,sy=X0.copy(),Y0.copy()
            for _ in range(4):
                q=cv2.remap(dep,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)-.45;sx=(X0-px*q-(X0-cx*W)*q*.10*(z-1)).astype(f32);sy=(Y0-py*q-(Y0-cy*H)*q*.10*(z-1)).astype(f32)
            if person:
                g=lambda m:cv2.remap(m,sx,sy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)
                b=np.sin(t*2*np.pi/3.6);hd=g(s.head);ch=g(s.chest);ev=g(s.env)
                an=np.deg2rad(look+.35*np.sin(t*1.3));ax,ay=.335*W,.56*H;dx,dy=sx-ax,sy-ay
                er=np.deg2rad(lift+.5*np.sin(t*1.05+.6));gx,gy=.66*W,.99*H;ex,ey=sx-gx,sy-gy
                sx=sx+hd*(dy*an)-ch*(sx-.36*W)*.0075*b+ev*(ey*er);sy=sy+hd*(-dx*an+1.6*b)+ch*(3.2*b)+(1-hd)*0+ev*(-ex*er)
            return sx.astype(f32),sy.astype(f32)
        bx,by=lay(s.db,0);B=cv2.remap(s.bg,bx,by,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
        B=cv2.GaussianBlur(B,(0,0),1.2+1.9*(z-1))
        fx,fy=lay(s.df,1);F=cv2.remap(s.fg,fx,fy,cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE);A=cv2.remap(s.al,fx,fy,cv2.INTER_LINEAR,borderMode=cv2.BORDER_REPLICATE)[...,None]
        o=B*(1-A)+F*A
        # darwaze ki dhoop, udti dhool
        L=np.exp(-((s.x/W-1.02)/.42)**2-((s.y/H-.4)/.6)**2)[...,None]*(.10+.02*np.sin(t*1.7));o=o+(np.array([170,215,255])-o*.35)*L
        D=np.zeros((H//2,W//2),np.float32)
        for a,b,c,e,g_ in s.dust:
            x=(a+t*(.006+.012*c)+.01*np.sin(t*.8+e*9))%1;y=(b-t*(.004+.01*e)+.012*np.sin(t*.6+c*9))%1;cv2.circle(D,(int(x*W/2*16),int(y*H/2*16)),int((.7+1.7*c*c)*16),float(.10+.26*e*(.6+.4*np.sin(t*2+g_*9))),-1,cv2.LINE_AA,4)
        o=o+cv2.resize(cv2.GaussianBlur(D,(0,0),1.3),(W,H))[...,None]*np.array([150,205,240])*(.35+1.6*np.clip(s.x/W-.3,0,1))[...,None]
        if glow:
            G=np.exp(-((s.x/W-.60)/.20)**2-((s.y/H-.86)/.24)**2)[...,None]*glow;o=o+np.array([70,170,255])*G*.55
        return o
def grade(o,t,n=[None]):
    if n[0] is None:
        y,x=np.mgrid[:H,:W].astype(np.float32);n[0]=(1-.42*np.clip(((x/W-.5)**2*3.2+(y/H-.5)**2*3.4-.25),0,1))[...,None]
    o=np.clip(o,0,255)/255;o=o+.10*(o*o*(3-2*o)-o);o=o*np.array([.95,.995,1.03])*n[0]
    R=np.random.default_rng(int(t*30));g=cv2.resize(R.standard_normal((H//2,W//2)).astype(np.float32),(W,H));return ((o+g[...,None]*.009).clip(0,1)*255).astype(np.uint8)
