import cv2,numpy as np,subprocess,sys,math
from PIL import Image,ImageDraw,ImageFont,ImageFilter
from plan import *
cv2.setNumThreads(1)
F={}
def font(s,w=700):
    return F.setdefault((s,w),ImageFont.truetype(f"f/P{w}.ttf",s,layout_engine=ImageFont.Layout.RAQM))
RED=(200,35,66);CREAM=(255,250,244)
def ease(x): x=min(max(x,0),1);return 1-(1-x)**3
def back(x): x=min(max(x,0),1);c=1.4;return 1+(c+1)*(x-1)**3+c*(x-1)**2
def pre(im): a=np.asarray(im).astype(np.float32);a[...,:3]*=a[...,3:]/255;return a
def shadow(im,r=10,op=.55,dy=4):
    al=im.getchannel("A");s=Image.new("RGBA",im.size,(25,8,10,0));s.putalpha(al.filter(ImageFilter.GaussianBlur(r)).point(lambda v:min(255,int(v*op*1.6))))
    o=Image.new("RGBA",im.size,(0,0,0,0));o.alpha_composite(s,(0,dy));o.alpha_composite(im);return o
def blit(fr,sp,cx,cy,sc=1,op=1):
    if op<=0 or sc<=0:return
    if abs(sc-1)>.002: sp=cv2.resize(sp,None,fx=sc,fy=sc,interpolation=cv2.INTER_AREA if sc<1 else cv2.INTER_LINEAR)
    h,w=sp.shape[:2];x=int(round(cx-w/2));y=int(round(cy-h/2))
    x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0:return
    s=sp[y0-y:y1-y,x0-x:x1-x]*op;r=fr[y0:y1,x0:x1];r*=1-s[...,3:]/255;r+=s[...,:3]
def capsprite(c,act):
    f=font(c["sz"]);ws=[w[0] for w in c["w"]];sp=c["sz"]*.42
    wd=[f.getlength(w) for w in ws];lines=[[]];cur=0
    for i,w in enumerate(wd):
        if cur+w>880 and lines[-1]: lines.append([]);cur=0
        lines[-1].append(i);cur+=w+sp
    lh=int(c["sz"]*1.5);im=Image.new("RGBA",(W,lh*len(lines)+60),(0,0,0,0));d=ImageDraw.Draw(im)
    asc=f.getmetrics()[0]
    for n,l in enumerate(lines):
        x=(W-sum(wd[i] for i in l)-sp*(len(l)-1))/2;cy=30+lh*n+lh/2;base=cy+c["sz"]*.33
        for i in l:
            if i==act:
                d.rounded_rectangle((x-15,cy-lh*.46,x+wd[i]+15,cy+lh*.46),radius=int(c["sz"]*.28),fill=RED+(255,))
            d.text((x,base),ws[i],font=f,fill=(255,255,255,255),anchor="ls");x+=wd[i]+sp
    return pre(shadow(shadow(im,16,.6,2),5,.75,3))
def pill(t,bg,fg,sz=46,icon=None):
    f=font(sz,700);w=int(f.getlength(t));h=int(sz*2);ic=h if icon else 0
    im=Image.new("RGBA",(w+int(sz*1.5)+int(ic*.75)+60,h+60),(0,0,0,0));d=ImageDraw.Draw(im)
    d.rounded_rectangle((30,30,im.width-30,30+h),radius=h//2,fill=bg+(255,))
    cy=30+h/2;x=30+sz*.75
    if icon=="check":
        r=h*.29;cx=30+h/2;d.ellipse((cx-r,cy-r,cx+r,cy+r),fill=RED+(255,));d.line([(cx-r*.45,cy),(cx-r*.1,cy+r*.38),(cx+r*.5,cy-r*.35)],fill=(255,255,255,255),width=5,joint="curve");x=30+h*.95
    if icon=="msg":
        r=h*.26;cx=30+h*.56;d.rounded_rectangle((cx-r*1.15,cy-r,cx+r*1.15,cy+r*.7),radius=12,fill=(255,255,255,255));d.polygon([(cx-r*.7,cy+r*.5),(cx-r*.7,cy+r*1.2),(cx,cy+r*.6)],fill=(255,255,255,255))
        for k in(-1,0,1): d.ellipse((cx+k*13-4,cy-8,cx+k*13+4,cy),fill=RED+(255,))
        x=30+h*1.02
    d.text((x,cy+sz*.34),t,font=f,fill=fg+(255,),anchor="ls")
    return pre(shadow(im,12,.4,6))
def hero():
    im=Image.new("RGBA",(W,340),(0,0,0,0));d=ImageDraw.Draw(im)
    d.text((W/2,150),"FitLine C-Balance",font=font(96,800),fill=(255,255,255,255),anchor="ms")
    return pre(shadow(im,14,.75,4))
PS=[pill(t,CREAM,(70,20,28),46,"check") for t,_ in PILLS]
HS=hero();HP=pill("मेरी daily routine का हिस्सा",RED,(255,255,255),44)
FL=pill("Apple + Pink Guava Flavour",RED,(255,255,255),52)
CT=pill("Message कीजिए",RED,(255,255,255),62,"msg")
cache={}
yy,xx=np.mgrid[0:H,0:W].astype(np.float32);r=np.sqrt(((xx-W/2)/(W*.75))**2+((yy-H/2)/(H*.72))**2)
VIG=(1-.16*np.clip(r-.45,0,1)**1.5)[...,None].astype(np.float32)
x=np.linspace(0,1,256);LUT=np.clip((x+.055*np.sin(2*np.pi*(x-.5))*.55)*255,0,255).astype(np.uint8)
def frame(img,z,cy,blur):
    # one high-quality resample from the 720p source to 1080p, zoom included
    s=1.5*z;ox=(720*s-W)/2;oy=(1280*s-H)*cy
    o=cv2.warpAffine(img,np.float32([[s,0,-ox+.25*s],[0,s,-oy+.25*s]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
    if blur>.01:
        acc=o.astype(np.float32)
        for k in range(1,7):
            q=1+blur*k/6;acc+=cv2.warpAffine(o,np.float32([[q,0,(1-q)*W/2],[0,q,(1-q)*H/2]]),(W,H),borderMode=cv2.BORDER_REPLICATE)
        o=np.clip(acc/7,0,255).astype(np.uint8)
    else:
        g_=cv2.GaussianBlur(o,(0,0),1.6);o=cv2.addWeighted(o,1.45,g_,-.45,0)
    o=cv2.LUT(o,LUT).astype(np.float32)
    m=o.mean(2,keepdims=True);o=m+(o-m)*1.06
    return o*VIG
def overlays(fr,t):
    for n,c in enumerate(CAP):
        if c["a"]<=t<c["b"]:
            act=0
            for i,w in enumerate(c["w"]):
                if t>=w[1]-.03: act=i
            if (n,act) not in cache: cache[(n,act)]=capsprite(c,act)
            p=(t-c["a"])/.17;blit(fr,cache[(n,act)],W/2,c["y"],.82+.18*back(p+.25),ease(p*1.6+.3))
    for i,(_,a) in enumerate(PILLS):
        if a<=t<PILL_END:
            o=ease((PILL_END-t)/.25);p=(t-a)/.35;sp=PS[i];x=50+sp.shape[1]/2-30
            blit(fr,sp,x-(1-back(p))*260,250+i*112,1,ease(p*1.8)*o)
    a,b=HERO
    if a<=t<b:
        o=ease((b-t)/.2);p=(t-a)/.45;blit(fr,HS,W/2,340+(1-ease(p))*50,1,ease(p)*o)
        p=(t-a-.3)/.4;blit(fr,HP,W/2,462,.7+.3*back(p),ease(p*2)*o)
    a,b=FLAV
    if a<=t<b: p=(t-a)/.4;blit(fr,FL,W/2,270,.7+.3*back(p),ease(p*2)*ease((b-t)/.15))
    a,b=CTA
    if a<=t:
        p=(t-a)/.4;pulse=1+.035*max(0,math.sin((t-a-.4)*2*math.pi/1.21)) if t>a+.4 else 1
        blit(fr,CT,W/2,1590,(.7+.3*back(p))*pulse,ease(p*2))
def seginfo(t):
    i=max(k for k in range(len(SEG)) if T0[k]<=t+1e-6);return i
def run(a,b,out,still=None):
    if still is None:
        enc=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","fast","-crf","15","-threads","1","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709",out],stdin=subprocess.PIPE)
    cur=None
    for n in range(a,b):
        t=n/FPS;i=seginfo(t);clip,sin,_,z,cy,tr=SEG[i];fn=round((t-T0[i]+sin)*FPS)
        if cur is None or cur[0]!=i:
            cap=cv2.VideoCapture(clip+".mp4");pos=0
            while pos<fn: cap.grab();pos+=1
            cur=(i,)
        ok,im=cap.read();img=im if ok else img
        end=T0[i+1] if i+1<len(SEG) else 1e9;nt=SEG[i+1][5] if i+1<len(SEG) else 0
        blur=0
        if tr and t-T0[i]<.21: q=1-ease((t-T0[i])/.21);z=z+.16*q;blur=.16*q
        if nt and end-t<.17: q=(1-(end-t)/.17)**2;z=z+.14*q;blur=max(blur,.14*q)
        if not tr and i in(1,2): z=z-.03*(1-ease((t-T0[i])/.18))
        fr=frame(img,z,cy,blur)[...,::-1].copy();overlays(fr,t)
        if n>=round(TOTAL*FPS)-6: fr*=(round(TOTAL*FPS)-1-n)/6*.9+.1
        o=np.clip(fr+.5,0,255).astype(np.uint8)[...,::-1]
        if still is None: enc.stdin.write(o.tobytes())
        else: cv2.imwrite(still,o)
    if still is None: enc.stdin.close();enc.wait()
if __name__=="__main__":
    if sys.argv[1]=="still":
        for t in map(float,sys.argv[2:]): run(round(t*FPS),round(t*FPS)+1,None,f"st_{t:05.2f}.png")
    else:
        k=int(sys.argv[1]);N=round(TOTAL*FPS);e=[N*j//4 for j in range(5)];run(e[k],e[k+1],f"part{k}.mp4")
