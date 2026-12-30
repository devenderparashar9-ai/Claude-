import sys,subprocess,math,numpy as np,cv2
from functools import lru_cache
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from tl import *
cv2.setNumThreads(1)
W,H,F=1080,1920,30; YEL=(255,205,40,255); WHT=(255,255,255,255)
FX="fonts/Mukta-ExtraBold.ttf"; FB="fonts/Mukta-Bold.ttf"
@lru_cache(None)
def font(p,s): return ImageFont.truetype(p,s,layout_engine=ImageFont.Layout.RAQM)
def ease(x): x=min(max(x,0),1); return 1-(1-x)**3
def back(x):
    x=min(max(x,0),1); c=1.9; return 1+(c+1)*(x-1)**3+c*(x-1)**2
@lru_cache(300)
def text(t,s,col,fp=FX,sw=8):
    f=font(fp,s); l,a,r,b=f.getbbox(t,stroke_width=sw); asc,desc=f.getmetrics(); p=26
    im=Image.new("RGBA",(r-l+2*p,asc+desc+2*p)); 
    sd=Image.new("RGBA",im.size); ImageDraw.Draw(sd).text((p-l,p+7),t,font=f,fill=(0,0,0,190),stroke_width=sw,stroke_fill=(0,0,0,190))
    im=sd.filter(ImageFilter.GaussianBlur(8)); ImageDraw.Draw(im).text((p-l,p),t,font=f,fill=col,stroke_width=sw,stroke_fill=(18,12,8,255))
    return np.array(im),p,f.getlength(t)
def blit(fr,im,cx,cy,sc=1.,al=1.):
    if al<=0.01 or sc<=.02: return
    if abs(sc-1)>.004: im=cv2.resize(im,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    h,w=im.shape[:2]; x=int(round(cx-w/2)); y=int(round(cy-h/2)); x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    s=im[y0-y:y1-y,x0-x:x1-x]; a=s[...,3:].astype(np.float32)*(al/255); d=fr[y0:y1,x0:x1]
    d[:]=(d*(1-a)+s[...,:3]*a+.5).astype(np.uint8)
def caption(fr,t):
    for a,e,w in CAPS:
        if a<=t<e:
            s=94
            while True:
                gap=s*.25; ims=[text(x[0],s,YEL if x[2] else WHT) for x in w]; ws=[i[2] for i in ims]; tot=sum(ws)+gap*(len(w)-1)
                lines=[list(range(len(w)))]
                if tot>900:
                    best=min(range(1,len(w)),key=lambda k:abs(sum(ws[:k])-sum(ws[k:]))); lines=[lines[0][:best],lines[0][best:]]
                if max(sum(ws[i] for i in L)+gap*(len(L)-1) for L in lines)<=900: break
                s-=4
            y=1385-(len(lines)-1)*52; fade=min(1,(e-t)/.08) if e-t<.08 else 1
            for L in lines:
                x=W/2-(sum(ws[i] for i in L)+gap*(len(L)-1))/2
                for i in L:
                    q=(t-w[i][1]+.04)/(.2 if w[i][2] else .13)
                    if q>0: blit(fr,ims[i][0],x+ws[i]/2,y+(1-ease(q))*18,(.6+.4*back(q)) if w[i][2] else .85+.15*ease(q),ease(q*1.5)*fade)
                    x+=ws[i]+gap
                y+=104
            return
@lru_cache(None)
def pill(n,title):
    f=font(FX,46); tw=f.getlength(title); w=int(tw+150); im=Image.new("RGBA",(w+40,130)); d=ImageDraw.Draw(im)
    s=Image.new("RGBA",im.size); ImageDraw.Draw(s).rounded_rectangle((20,24,20+w,112),44,fill=(0,0,0,150)); im=s.filter(ImageFilter.GaussianBlur(8)); d=ImageDraw.Draw(im)
    d.rounded_rectangle((20,18,20+w,106),44,fill=(22,16,12,225),outline=(255,205,40,255),width=3)
    d.ellipse((28,26,100,98),fill=YEL); d.text((64,62),str(n),font=font(FX,48),fill=(22,16,12,255),anchor="mm"); d.text((118,62),title,font=f,fill=WHT,anchor="lm"); return np.array(im)
def stage(fr,t):
    # progress segments, 5 stages
    if T[3]-.1<t<T[16]:
        o=ease((t-T[3])/.4)*min(1,(T[16]-t)/.3); x0=170; tw=740; g=12; sw=(tw-4*g)/5
        ov=fr[238:252].copy()
        for i,(n,ti,a,b) in enumerate(ST):
            xa=int(x0+i*(sw+g)); xb=int(xa+sw); cv2.rectangle(ov,(xa,3),(xb,10),(235,235,235),-1) if t<a else None
            if t>=a:
                p=min(1,(t-a)/(b-a)); cv2.rectangle(ov,(xa,3),(xb,10),(150,150,150),-1); cv2.rectangle(ov,(xa,2),(int(xa+sw*p),11),YEL[:3],-1)
        fr[238:252]=cv2.addWeighted(ov,.9*o,fr[238:252],1-.9*o,0)
    for n,ti,a,b in ST:
        if a<=t<b:
            q=(t-a)/.35; r=min(1,(b-t)/.15); im=pill(n,ti); blit(fr,im,W/2-(1-ease(q))*260,320,1,ease(q)*r)
# callouts: text, start,end, clip-time-independent source point, label offset
CO=[("कद्दूकस की हुई अदरक",S[13][0]+.45,S[14][0],.49,.685,90,-420),
("दरदरी कुटी काली मिर्च",S[17][0]+.2,S[18][0],.50,.60,60,-430),("काली मिर्च",S[26][0]+.35,S[27][0]-.15,.42,.42,130,-330),("देसी घी",S[31][0]+.45,S[32][0]-.1,.62,.44,-260,-260),("मेरा फेवरेट कप",S[19][0]+.3,S[20][0]-.1,.50,.33,130,-0)]
@lru_cache(None)
def lab(t):
    f=font(FX,50); tw=f.getlength(t); w=int(tw+56); im=Image.new("RGBA",(w+40,124)); d=ImageDraw.Draw(im); d.rounded_rectangle((20,18,20+w,104),20,fill=(255,205,40,245)); d.text((20+w/2,62),t,font=f,fill=(22,16,12,255),anchor="mm"); return np.array(im)
def callout(fr,t,M):
    for tx,a,b,sx,sy,dx,dy in CO[:4]:
        if a<=t<b:
            q=(t-a); px=M[0,0]*sx*720+M[0,2]; py=M[1,1]*sy*1280+M[1,2]; al=min(1,(b-t)/.12)
            w=lab(tx).shape[1]/2; lx=min(max(px+dx,w+20),W-w-20); ly=max(py+dy,480); e=ease(q/.3); r=int(10+5*math.sin(q*7)); ov=fr.copy()
            cv2.line(ov,(int(px),int(py)),(int(px+(lx-px)*e),int(py+(ly-py)*e)),(255,255,255),5,cv2.LINE_AA); cv2.circle(ov,(int(px),int(py)),r+12,(255,205,40),4,cv2.LINE_AA); cv2.circle(ov,(int(px),int(py)),10,(255,255,255),-1,cv2.LINE_AA)
            fr[:]=cv2.addWeighted(ov,al,fr,1-al,0); blit(fr,lab(tx),lx,ly,.5+.5*back((q-.12)/.3),ease((q-.12)/.15)*al)
@lru_cache(None)
def heart(s):
    z=4;im=Image.new("RGBA",(s*z,s*z)); d=ImageDraw.Draw(im); p=[]
    for k in range(200):
        u=k*math.pi/100; p.append((s*z*(.5+16*math.sin(u)**3/38),s*z*(.46-(13*math.cos(u)-5*math.cos(2*u)-2*math.cos(3*u)-math.cos(4*u))/38)))
    d.polygon(p,fill=(238,38,62,255)); return np.array(im.resize((s,s),Image.LANCZOS))
@lru_cache(None)
def btn(t,col,tc):
    f=font(FX,60); w=int(f.getlength(t)+90); im=Image.new("RGBA",(w+40,160)); s=im.copy(); ImageDraw.Draw(s).rounded_rectangle((20,32,20+w,142),55,fill=(0,0,0,170)); im=s.filter(ImageFilter.GaussianBlur(9)); d=ImageDraw.Draw(im); d.rounded_rectangle((20,22,20+w,132),55,fill=col); d.text((20+w/2,79),t,font=f,fill=tc,anchor="mm"); return np.array(im)
def line(fr,s,size,y,q,cols=None):
    ims=[text(x.lstrip("*"),size,YEL if x[0]=="*" else WHT) for x in s.split(" ")]; g=size*.25; x=W/2-(sum(i[2] for i in ims)+g*(len(ims)-1))/2
    for k,i in enumerate(ims):
        p=(q-k*.07)/.28; blit(fr,i[0],x+i[2]/2,y+(1-ease(p))*36,.7+.3*back(p),ease(p*1.4)); x+=i[2]+g
def titles(fr,t):
    if t<HOOK:
        o=min(1,(HOOK-t)/.1); f0=fr.copy()
        yy=np.linspace(-1,1,760)[:,None,None]; fr[900:1660]=(fr[900:1660]*(1-.5*o*(1-np.abs(yy))**.6)).astype(np.uint8)
        if t<1.5: line(fr,"गर्म *हल्दी *पानी",128,1190,t+.10); line(fr,"में आख़िर में…",112,1335,t-.12)
        else: line(fr,"*क्या मिलाया?",146,1215,t-1.5+.05); line(fr,"अंत तक देखिए",92,1370,t-1.85)
        if o<1: fr[:]=cv2.addWeighted(fr,o,f0,1-o,0)
    if t>=CT:
        q=t-CT; line(fr,"ऐसी ही *मज़ेदार और",88,640,q-.1); line(fr,"*काम *की वीडियो के लिए",88,755,q-.35)
        pu=1+.035*math.sin(max(q-1.2,0)*6); p=(q-.75)/.35; blit(fr,btn("FOLLOW करें",(238,38,62,255),WHT),W/2-55,930,(.5+.5*back(p))*pu,ease(p)); blit(fr,heart(120),W/2+235,930,(.4+.6*back((q-.95)/.35))*(1+.12*math.sin(max(q-1.2,0)*9)),ease((q-.95)/.2))
        if q>1.45: line(fr,"वीडियो पसंद आई तो *LIKE करें",68,1130,q-1.45); line(fr,"और *SAVE ज़रूर करें!",80,1235,q-1.75)
# grade
g=np.arange(256)/255.
def curve(x,gain): 
    y=np.clip(x*gain,0,1)**.80; y=y+ .10*(y-.5)*(1-(2*y-1)**2)*2*.9; return np.clip(y*255,0,255)
LUT=np.stack([curve(g,1.075),curve(g,1.0),curve(g,.90)],-1).astype(np.uint8)[None]
yv,xv=np.mgrid[0:H,0:W]; VG=(1-.26*np.clip(((xv/W-.5)**2*1.6+(yv/H-.5)**2*1.5)/.5,0,1)**1.3); VG=cv2.merge([(VG*256).astype(np.uint16)]*3)
def grade(f):
    f=cv2.LUT(f,LUT); gr=cv2.cvtColor(cv2.cvtColor(f,cv2.COLOR_RGB2GRAY),cv2.COLOR_GRAY2RGB); return cv2.addWeighted(f,1.13,gr,-.13,0)
def load(s):
    st,c,a,sp,z0,z1,fx,fy,fl,en=s; fps=90 if sp<.8 else 30; dur=(en-st)*sp+.15
    vf="hqdn3d=1.5:1.5:4:4,"+(f"minterpolate=fps={fps}:mi_mode="+("blend" if "f" in fl else "mci:me_mode=bidir") if fps==90 else "fps=30")
    r=subprocess.run(["ffmpeg","-v","error","-ss",f"{a:.3f}","-i",f"{c}.mp4","-t",f"{dur:.3f}","-vf",vf,"-f","rawvideo","-pix_fmt","rgb24","-"],capture_output=True).stdout
    fr=np.frombuffer(r,np.uint8).reshape(-1,1280,720,3); return fr,fps
def render(s,t,data):
    st,c,a,sp,z0,z1,fx,fy,fl,en=s; fr,fps=data; u=(t-st)/(en-st); src=fr[min(int((t-st)*sp*fps+.5),len(fr)-1)]
    e=u*u*(3-2*u)*.4+u*.6; z=z0+(z1-z0)*e; q=t-st
    if st>0: z*=1+.07*(1-ease(q/.22))
    if t<HOOK and st==0: z*=1+.12*(1-ease(q/.35))
    k=1.5*z; cx=min(max(fx*720,360/z),720-360/z); cy=min(max(fy*1280,640/z),1280-640/z)
    M=np.array([[k,0,W/2-cx*k],[0,k,H/2-cy*k]]); o=cv2.warpAffine(grade(src),M,(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REFLECT)
    bl=cv2.GaussianBlur(o,(0,0),2.2); o=cv2.addWeighted(o,1.65,bl,-.65,0)
    w=0
    if "w" in fl and q<.17: w=1-q/.17
    if s[-1]-t<.10 and any(x[0]==en and "w" in x[8] for x in S): w=1-(en-t)/.10
    if w>.05:
        n=int(130*w)|1; o=cv2.blur(o,(1,n)) if int(st*10)%2 else cv2.blur(o,(n,1)); o=cv2.convertScaleAbs(o,alpha=1,beta=18*w)
    o=((o.astype(np.uint16)*VG)>>8).astype(np.uint8)
    if "c" in fl: o=cv2.convertScaleAbs(o,alpha=1-.5*ease(q/.5))
    return o,M
def frame(t,data,s):
    o,M=render(s,t,data); callout(o,t,M); stage(o,t); caption(o,t); titles(o,t); return o
if __name__=="__main__":
    if sys.argv[1]=="still":
        for x in sys.argv[2:]:
            t=float(x); s=[s for s in S if s[0]<=t<s[-1]][0]; d=load(s); Image.fromarray(cv2.resize(frame(t,d,s),(432,768),interpolation=cv2.INTER_AREA)).save(f"an/st_{t:06.2f}.png")
    else:
        lo,hi,out=int(sys.argv[1]),int(sys.argv[2]),sys.argv[3]
        p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r","30","-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","16","-threads","1","-bf","2","-g","30","-color_primaries","bt709","-color_trc","bt709","-colorspace","bt709",out],stdin=subprocess.PIPE)
        cur=None
        for n in range(lo,hi):
            t=n/F; s=[s for s in S if s[0]<=t+1e-6<s[-1]][0]
            if s is not cur: data=load(s); cur=s
            p.stdin.write(frame(t,data,s).tobytes())
        p.stdin.close(); p.wait()
