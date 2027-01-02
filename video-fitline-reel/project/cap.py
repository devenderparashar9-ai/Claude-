import json,numpy as np,cv2,re
from PIL import Image,ImageDraw,ImageFont
w2=json.load(open("w2.json"));w1=json.load(open("w.json"))
T=sum([w2[k] for k in("0","10","20","30","40")],[])+[w for w in w1 if w[1]>=49.7]
TXT="""सुबह के *सात बजते हैं / आँखें खुलती हैं / लेकिन बिस्तर से / उठने का बिल्कुल / *मन *नहीं करता / क्या आपके साथ भी / ऐसा होता है?
जैसे तैसे उठे, / तैयार हुए, / नाश्ता किया / और निकल पड़े / अपने काम पर / लेकिन *Office / पहुँचते पहुँचते / ऐसा लगने लगा / जैसे शरीर में / बिल्कुल *Energy / ही *नहीं है
काम करने का / *मन *नहीं, / *Active रहने का / *मन *नहीं / और फिर मैंने सोचा / क्या सिर्फ दिन भर / काम करना ही / *थकान की वजह है?
या फिर मैं अपनी / *नींद, *खानपान / और *Daily *Nutrition / पर सही *ध्यान / नहीं दे रहा / क्योंकि शरीर को / ज़रूरी *Vitamins / और *पोषक *तत्व / भी चाहिए
और वो है / *FitLine *Activize / *Oxy *Plus / इसमें मौजूद हैं / कई *Vitamins / और इसका / *Blackcurrant *Flavour / इसे एक *अलग / *पहचान देता है
वीडियो को *Like करें, / चैनल को *Subscribe करें / और ऐसी *Tips के लिए / *Save करके मुझे / *Follow करें / *FitLine *Activize / *Order करने के लिए / मेरी *Bio में दिए / *Link पर *Click करें / वहाँ से अपना / *Order कर सकते हैं"""
ph=[p.split() for p in re.split(r"\s*/\s*|\n",TXT)]
n=sum(map(len,ph))

FS=104
def font(sz,f="fonts/Baloo2.ttf"):
  F=ImageFont.truetype(f,sz,layout_engine=ImageFont.Layout.RAQM)
  F.set_variation_by_axes([800]);return F
F=font(FS);YEL=(255,214,10);RED=(235,28,46)
def sprite(t,f,fill,stroke=9,pill=None,pad=40):
  l,tp,r,b=f.getbbox(t);asc,desc=f.getmetrics();w=int(f.getlength(t))
  W,H=w+2*pad,asc+desc+2*pad//2
  im=Image.new("RGBA",(W,H),(0,0,0,0));d=ImageDraw.Draw(im);y=pad//2
  if pill:
    d.rounded_rectangle((pad-17,y+6,W-pad+17,H-y-6),26,fill=pill+(255,));d.text((pad,y),t,font=f,fill=fill)
  else:
    sh=Image.new("RGBA",(W,H),(0,0,0,0));ImageDraw.Draw(sh).text((pad,y+7),t,font=f,fill=(0,0,0,200),stroke_width=stroke+2,stroke_fill=(0,0,0,200))
    sh=Image.fromarray(cv2.GaussianBlur(np.array(sh),(0,0),5));im=Image.alpha_composite(im,sh)
    d=ImageDraw.Draw(im);d.text((pad,y),t,font=f,fill=(8,8,12),stroke_width=stroke,stroke_fill=(8,8,12));d.text((pad,y),t,font=f,fill=fill)
  a=np.array(im).astype(np.float32);a[...,3]/=255;return a
def paste(fr,s,cx,cy,sc=1.,op=1.):
  if sc!=1:
    k=s.copy();k[...,:3]*=k[...,3:];k=cv2.resize(k,None,fx=sc,fy=sc,interpolation=cv2.INTER_LINEAR)
  else:k=s.copy();k[...,:3]*=k[...,3:]
  h,w=k.shape[:2];x,y=int(round(cx-w/2)),int(round(cy-h/2))
  x0,y0=max(x,0),max(y,0);x1,y1=min(x+w,1080),min(y+h,1920)
  if x1<=x0 or y1<=y0:return
  k=k[y0-y:y1-y,x0-x:x1-x];r=fr[y0:y1,x0:x1].astype(np.float32)
  fr[y0:y1,x0:x1]=np.clip(r*(1-k[...,3:]*op)+k[...,2::-1]*op,0,255).astype(np.uint8)
def cy(t):return 1000 if t>=49.7 else 1190 if 45.1<=t<49.7 else 1370
P=[];i=0
for p in ph:
  ws=[]
  for w in p:
    t,a,b,_=T[i];i+=1;k=w[0]=="*";ws.append([w.lstrip("*"),a,b,k])
  P.append(ws)
# first word after a pause: whisper starts some words early
OUT=[]
for j,ws in enumerate(P):
  st=ws[0][1];nx=P[j+1][0][1] if j+1<len(P) else 60
  en=min(nx,ws[-1][2]+.45);txt=" ".join(x[0] for x in ws);fs=FS
  f=F
  tot=f.getlength(txt)
  if tot>900:fs=int(FS*900/tot);f=font(fs)
  sp=f.getlength(" ")*1.7;wd=[f.getlength(x[0]) for x in ws];x=540-(sum(wd)+sp*(len(ws)-1))/2
  acc=RED if (40<=st<45.1 or st>=49.7) else YEL;L=[]
  for (w,a,b,k),d in zip(ws,wd):
    L.append(dict(cx=x+d/2,a=a,n=sprite(w,f,YEL if k else (255,255,255)),h=sprite(w,f,(255,255,255) if acc==RED else (15,15,15),pill=acc)));x+=d+sp
  OUT.append(dict(st=st,en=en,L=L,cy=cy(st),fs=fs,t=txt))
HF=font(118);HK=[sprite("सुबह उठते ही",HF,(255,255,255),11),sprite("थकान?",font(190),YEL,14)]
def pop(u):  # overshoot
  return 1. if u>=1 else .55+.45*(1+2.2*(u-1)**3+1.2*(u-1)**2)
def draw(fr,t):
  if .15<=t<3.3:
    o=min(1,(3.3-t)/.2)
    paste(fr,HK[0],540,1330,pop((t-.15)/.25),o)
    if t>.55:paste(fr,HK[1],540,1490,pop((t-.55)/.25),o)
  for p in OUT:
    if p["st"]-.03<=t<p["en"]-.03:
      L=p["L"];act=max([q for q,w in enumerate(L) if w["a"]-.03<=t] or [0])
      for q,w in enumerate(L[:act+1]):
        if q!=act:paste(fr,w["n"],w["cx"],p["cy"])
      w=L[act];paste(fr,w["h"],w["cx"],p["cy"],pop((t-w["a"]+.06)/.16))
if __name__=="__main__":
  print(min(p["fs"] for p in OUT),[p["t"] for p in OUT if p["fs"]<90])
  import subprocess;ims=[]
  for t in (1.2,4.5,7.6,18.8,23.9,28.3,33.3,38.1,42.0,46.8,50.5,57.6):
    subprocess.run(f"ffmpeg -v error -y -ss {t} -i src.mp4 -vf scale=1080:1920 -frames:v 1 q.png".split());f=cv2.imread("q.png");draw(f,t);ims.append(cv2.resize(f,(360,640),interpolation=3))
  cv2.imwrite("cap.jpg",np.vstack([np.hstack(ims[:6]),np.hstack(ims[6:])]))
