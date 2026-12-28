"""python make.py part <n> | audio      env: IMG DEP OUT ST(stock folder)"""
import sys,os,subprocess as sp,numpy as np,cv2;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
E=os.environ;O=E["OUT"];DUR=28.3;D=os.path.dirname(os.path.abspath(__file__))
ss=lambda x:(lambda x:x*x*(3-2*x))(min(1,max(0,x)));mix=lambda a,b,q:tuple(u+(v-u)*q for u,v in zip(a,b))
# (shuru, khatam, kaam, title, title kab)
S=[(0,4.35,"cash","a",.35),(4.35,7.45,"h1",None,0),(7.45,11.35,"h2","b",2.6),(11.35,14.6,"h3","c",1.2),(14.6,17.45,"mandi","d",.75),(17.45,20.6,"shop","e",.6),(20.6,28.3,"h4","f",5.75)]
CL={"cash":(E.get("ST","")+"/15534764.mp4",.3,"crop=2880:1620:480:400"),"mandi":(E.get("ST","")+"/../m.mp4",7,"null"),"shop":(E.get("ST","")+"/29625844.mp4",16.5,"crop=1216:684:704:40")}
def part(k):
    from hero import Hero,grade,W,H
    a,z,kind,tt,at=S[k];n0,n1=round(a*30),round(z*30);T=cv2.imread(f"{O}/t_{tt}.png",-1).astype(np.float32) if tt else None
    h=Hero(E["IMG"],E["DEP"]) if kind[0]=="h" and kind!="shop" else None;rd=None
    if h is None:
        f,st,vf=CL[kind];rd=sp.Popen(["ffmpeg","-v","error","-ss",str(st),"-i",f,"-vf",f"fps=30,{vf},scale=1920:1080:flags=lanczos,unsharp=5:5:0.5","-f","rawvideo","-pix_fmt","bgr24","-"],stdout=sp.PIPE)
    w=sp.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s","1920x1080","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",f"{O}/s{k}.mp4"],stdin=sp.PIPE);L=None
    for i in range(n1-n0):
        t=i/30;q=t/(z-a);e=ss(q)
        if kind=="h1":o=h.frame(t,mix((.5,.5,1.05,-46,-3),(.485,.485,1.13,40,5),q),-.6+1.6*ss((t-.8)/1.4),0)
        elif kind=="h2":o=h.frame(t+4,mix((.57,.66,1.45,34,0),(.585,.665,1.55,-30,0),q),.3,-1.2+.9*e)
        elif kind=="h3":o=h.frame(t+9,mix((.44,.38,1.42,-34,4),(.42,.37,1.54,30,-4),q),.4-1.7*ss((t-.3)/1.1)+1.2*ss((t-2)/1),0)
        elif kind=="h4":p=ss((t-1.1)/4.6);o=h.frame(t+14,mix((.5,.5,1.06,46,0),(.575,.66,1.52,-34,4),p),.9*ss((t-.4)/1.5)+.7*ss((t-3)/1.6),-1.0*ss((t-2.6)/2),ss((t-3.5)/2.4)*(1+.10*np.sin(t*4.4)))
        else:
            b=rd.stdout.read(W*H*3)
            if len(b)==W*H*3:L=np.frombuffer(b,np.uint8).reshape(H,W,3)
            o=L.astype(np.float32);Z=1+.05*q;M=np.float32([[Z,0,960*(1-Z)],[0,Z,540*(1-Z)]]);o=cv2.warpAffine(o,M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        o=grade(o,a+t).astype(np.float32)
        if T is not None and t>at:
            u=ss((t-at)/.32);Z=1.10-.10*u+.012*(t-at);ys,xs=np.nonzero(T[...,3]>9);cx,cy=(xs.min()+xs.max())/2,(ys.min()+ys.max())/2;X=cv2.warpAffine(T,np.float32([[Z,0,cx*(1-Z)],[0,Z,cy*(1-Z)]]),(W,H),flags=cv2.INTER_LINEAR);A=X[...,3:]/255*u;o=o*(1-A)+X[...,:3]*A
        if k==0 and t<.25:o*=t/.25
        if kind=="h4" and z-a-t<.55:o*=max(0,(z-a-t)/.55)
        if k==4 and t<.14:o=o+(np.array([200,235,255])-o)*.55*(1-t/.14)
        w.stdin.write(o.clip(0,255).astype(np.uint8).tobytes())
    w.stdin.close();w.wait();print("DONE",k,n1-n0)
def audio():
    import soundfile as sf,librosa;os.chdir(D+"/..");src=open("sound.py").read();a=src.index("t_=lambda");b=src.index("L=TL[");c=src.index("def whoosh");G={"np":np,"SR":48000,"rng":np.random.default_rng(23)};exec(src[a:b],G);exec(src[c:src.index("\n",src.index("def popx"))],G)
    SR=48000;N=int(DUR*SR);v=np.zeros(N);add=G["add"]
    for f,at in(("r000",.3),("r009",7.7),("r010",11.75),("r011",14.9),("r012",20.95)):x,s=sf.read(f"audio/{f}.wav");x=librosa.resample(x.astype(np.float32),orig_sr=s,target_sr=SR);add(v,x/np.sqrt(np.mean(x[np.abs(x)>.02]**2))*.115,at)
    mus=np.zeros(N)
    def bed(a,z,g,**k):x=G["groove"](z-a,**k);add(mus,x/np.sqrt(np.mean(x**2))*g,a)
    bed(0,7.6,.034,root=50,bpm=88);bed(14.3,20.9,.036,root=50,bpm=104);bed(20.6,DUR,.032,root=43,bpm=72,drum=0)
    e=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));mus*=1/(1+np.clip(e/.05,0,1)*.9)
    fx=np.zeros(N)
    for s in S[1:]:add(fx,G["whoosh"](.42),s[0]-.2,.05)
    t=np.arange(int(.5*SR))/SR;r=G["noise"](.5,1800,9000)[:len(t)]*(np.sin(2*np.pi*7*t)**4)*np.exp(-t*3)
    for at in(.5,1.2,1.9,2.7,8.0,9.9,24.2):add(fx,r,at,.045)
    t=np.arange(int(.35*SR))/SR;hb=np.sin(2*np.pi*(52*t+2.2*(1-np.exp(-t*30))))*np.exp(-t*13)
    for i in range(5):add(fx,hb,23.9+i*.92,.32);add(fx,hb,24.14+i*.92,.22)
    m=v+mus+fx;f=np.minimum(1,(N-np.arange(N))/SR/.6);sf.write(O+"/mix.wav",m*f/max(1,np.abs(m).max()/.95),SR)
if sys.argv[1]=="audio":audio()
else:[part(int(k)) for k in sys.argv[2:]]
