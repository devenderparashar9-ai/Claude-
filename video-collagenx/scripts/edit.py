import cv2,json,wave,subprocess,numpy as np,sys
from concurrent.futures import ThreadPoolExecutor
cv2.setNumThreads(1)
W,H,F,SR=1080,1920,24,44100
# clip,start,end, zoom0,zoom1, cx,cy(source frac centre), newclip?
S=[("c",.38,4.86,1.0,1.05,.5,.45,0),("c",5.5,9.25,1.13,1.19,.5,.42,0),
("a",0,3.33,1.32,1.36,.5,0,1),("a",3.33,5.125,1.43,1.47,.52,0,0),("a",5.125,6.6,1.38,1.46,.30,.45,0),("a",6.96,9.25,1.21,1.27,.5,0,0),
("b",.3,7.6,1.0,1.06,.5,.42,1),
("d",.42,5.0,1.0,1.05,.5,.45,1),("d",5.0,7.72,1.0,1.03,.5,.5,0),
("e",1.15,4.42,1.31,1.35,.5,0,1),("e",5.2,9.0,1.45,1.5,.5,0.02,0),
("d",5.1,8.0,1.0,1.05,.5,.5,1)]
SP=[1]*11+[.8]
G={"a":(1.04,1.05),"b":(1.16,1.08),"c":(1.22,1.08),"d":(1.10,1.05),"e":(1.03,1.05)}
n=[round((s[2]-s[1])/v*F) for s,v in zip(S,SP)]
T=[sum(n[:i])/F for i in range(len(n)+1)]; print("starts",[round(t,2) for t in T])
def load(x):
  c=cv2.VideoCapture(x+".mp4");o=[]
  while 1:
    k,f=c.read()
    if not k:break
    o.append(f)
  return o
V={x:load(x) for x in "abcde"}
AL=np.load("alpha.npy");st=(AL>.2).astype(np.uint8);K=cv2.getStructuringElement(2,(7,7))
edge=cv2.dilate(st,K)-cv2.erode(st,cv2.getStructuringElement(2,(5,5)))
def unmark(f):
  r=f[1100:1220,540:660].astype(np.float32);a=AL[...,None]
  f[1100:1220,540:660]=cv2.inpaint(np.clip((r-255*a)/(1-a),0,255).astype(np.uint8),edge,3,cv2.INPAINT_TELEA)
for x in V:
  for f in V[x]: unmark(f)
# --- remove burned-in captions
def clean(x,a,b,ca,cb,y0=.70,y1=.925):
  fr=V[x];core=np.stack([f[int(y0*1280):int(y1*1280)] for f in fr[int(ca*F):int(cb*F):3]])
  m=(core.min(3).min(0)>165).astype(np.uint8)
  t=m.astype(bool); m=cv2.dilate(m,cv2.getStructuringElement(2,(11,11)))
  cnt=0
  def one(i):
    r=fr[i][int(y0*1280):int(y1*1280)]
    if t.sum()<50 or np.mean(r.min(2)[t]>130)<.5: return 0
    fr[i][int(y0*1280):int(y1*1280)]=cv2.inpaint(r,m,5,cv2.INPAINT_TELEA); return 1
  with ThreadPoolExecutor(4) as p: cnt=sum(p.map(one,range(int(a*F),min(len(fr),int(b*F)))))
  print("clean",x,a,b,"mask",int(t.sum()),"frames",cnt)
clean("a",5.125,6.96,5.4,6.8)
LUT={k:np.array([255*(i/255)**(1/g) for i in range(256)]).astype(np.uint8) for k,(g,_) in G.items()}
def frame(j):
  i=max(k for k in range(len(S)) if sum(n[:k])<=j); q=j-sum(n[:i]); s=S[i]
  p=q/max(1,n[i]-1); z=s[3]+(s[4]-s[3])*p
  if s[7]: z*=1+.22*max(0,1-q/6)**2           # snap zoom on new scene
  elif i: z*=1+.035*max(0,1-q/4)
  f=V[s[0]][min(len(V[s[0]])-1,int(s[1]*F+q*SP[i]+.5))]
  w,h=720/z,1280/z; x=np.clip(s[5]*720-w/2,0,720-w); y=np.clip(s[6]*1280-h/2,0,1280-h)
  if s[0]=="a" and s[1]==5.125: x=min(x,524-w)
  k=W/w; o=cv2.warpAffine(f,np.float32([[k,0,-x*k+(k-1)/2],[0,k,-y*k+(k-1)/2]]),(W,H),flags=cv2.INTER_LANCZOS4,borderMode=cv2.BORDER_REPLICATE)
  o=cv2.addWeighted(o,1.45,cv2.GaussianBlur(o,(0,0),1.6),-.45,0)
  o=cv2.LUT(o,LUT[s[0]]); g=cv2.cvtColor(cv2.cvtColor(o,cv2.COLOR_BGR2GRAY),cv2.COLOR_GRAY2BGR); a=G[s[0]][1]
  o=cv2.addWeighted(o,a,g,1-a,0)
  if s[7] and q<4: o=cv2.addWeighted(o,1,o,0,[38,20,9,0][q])
  return o.tobytes()
# --- captions
FIX={"खुबसूर्ती":"खूबसूरती","बॉड़ी":"बॉडी","महतुपूर्ण":"महत्वपूर्ण","कॉलेजन":"कोलाजन","हड्डियों":"हड्डियों","जोडों":"जोड़ों","जोडे":"जुड़े","बताईए,":"बताइए,","प्रोड़क्ट्स":"products","रखिये,":"रखिए,","लगजरी":"luxury","प्रात्मिक्ता":"प्राथमिकता","जरूरी":"ज़रूरी","सिर्फ":"सिर्फ़","है.":"है।","कोलाजन।":"कोलाजन!","ब्यूटी":"Beauty","लाइन":"line","एक्सिलेंस":"Excellence","फोर":"for","जॉइंट्स":"Joints","इंसाइड":"Inside","आउट":"Out","ग्राम":"ग्राम"}
def at(t): h=int(t//3600);return f"{h}:{int(t//60)%60:02d}:{t%60:05.2f}"
ev=[];tv=lambda w:w
def mapt(x,t):
  for i,s in enumerate(S[:11]):
    if s[0]==x and s[1]<=t<s[2]: return i,T[i]+t-s[1]
  return None
marks={}
for x in "cabde":
  L=[]
  for (w,a,b) in json.load(open(x+".json")):
    if x=="a" and w=="और": a=6.98
    if x=="d" and a>7.7: continue
    a=max(a,min(s[1] for s in S if s[0]==x)); 
    if x=="c" and w=="लेकिन": a=5.55
    if x=="e" and w=="अपनी": a=5.22
    r=mapt(x,(a+b)/2)
    if r is None: print("skip",x,w);continue
    i=r[0]; s=S[i]; A=T[i]+max(a,s[1])-s[1]; B=T[i]+min(b,s[2])-s[1]
    w=FIX.get(w,w); marks[(x,w,round(a,1))]=A
    L.append([w,A,B,i])
  if x=="d":  # join brand name
    k=[l[0] for l in L].index("line"); L[k-1][0]="Beautyline";L[k-1][2]=L[k][2];L.pop(k)
    for l in L:
      if l[0]=="कोलाजन": l[0]="Collagen"
  CT=dict(c=[3,3,4,3,3,3,3,3,3,4],a=[2,3,3,3,3,3,4,4,1],b=[1,3,3,3,2,3,4,2,2],d=[5,1,2,3,3,2,2,4],e=[2,3,3,2,2,3,2,3,2])[x]
  assert sum(CT)==len(L),(x,len(L),[l[0] for l in L]); g=[]; q0=0
  for q in CT: g.append(L[q0:q0+q]); q0+=q
  for k,c in enumerate(g):
    endseg=T[c[0][3]+1]; nx=g[k+1][0][1] if k+1<len(g) else endseg
    gend=min(nx,c[-1][2]+.45,endseg)
    for m,l in enumerate(c):
      e=c[m+1][1] if m+1<len(c) else gend
      txt=" ".join((r"{\1c&H2EE6E0&\fscx108\fscy108}"+q[0]+r"{\1c&HFFFFFF&\fscx100\fscy100}") if q is l else q[0] for q in c)
      pop=r"{\fscx88\fscy88\t(0,90,\fscx100\fscy100)}" if m==0 else ""
      ev.append(f"Dialogue: 1,{at(l[1])},{at(e)},Cap,,0,0,{250 if x=="d" else 0},,{pop}{txt}")
def M(x,w): return next(v for (a,b,_),v in marks.items() if a==x and b.startswith(w))
pops=[]
chip=lambda t,e,x,y,txt:ev.append(f"Dialogue: 2,{at(t)},{at(e)},Chip,,0,0,0,,{{\\pos({x},{y})\\fad(0,120)\\fscx60\\fscy60\\t(0,110,\\fscx106\\fscy106)\\t(110,180,\\fscx100\\fscy100)}}{txt}")
be=T[6]+6-.3-.02
for w,xx,lab in (("त्वचा",215,"त्वचा"),("हड्डियों",540,"हड्डियाँ"),("जोड़ों",865,"जोड़")):
  t=M("b",w); t=max(t,T[6]+3.9583-.3); chip(t,be,xx,1160,lab); pops.append(t)
def top(t,e,y,st,txt,d=0): ev.append(f"Dialogue: 2,{at(t)},{at(e)},{st},,0,0,0,,{{\\move(540,{y+40},540,{y},{d},{d+220})\\fad(220,150)}}{txt}")
t=T[8]+1.1; top(t,T[9],215,"Chip","210 g  |  30 servings"); pops.append(t)
E0=T[11]
top(E0+.15,T[12],130,"Brand","collagenX"); top(E0+.35,T[12],265,"Sub","Beauty Inside Out")
top(E0+.9,T[12],1560,"Chip","210 g  |  30 servings"); top(E0+1.3,T[12],1710,"Sub","Save करें  •  Share करें"); pops+=[E0+.9]
open("x.ass","w").write(f"""[Script Info]
ScriptType: v4.00+
PlayResX: {W}
PlayResY: {H}
WrapStyle: 0
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,SecondaryColour,OutlineColour,BackColour,Bold,Italic,Underline,StrikeOut,ScaleX,ScaleY,Spacing,Angle,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV,Encoding
Style: Cap,Mukta ExtraBold,142,&H00FFFFFF,&H00FFFFFF,&H00151A10,&H80000000,0,0,0,0,100,100,0,0,1,8,4,2,60,60,400,1
Style: Chip,Mukta ExtraBold,90,&H00182A10,&H0,&H002EE6E0,&H0,0,0,0,0,100,100,0,0,3,14,0,5,20,20,20,1
Style: Brand,Mukta ExtraBold,215,&H002EE6E0,&H0,&H00151A10,&H80000000,0,0,0,0,100,100,0,0,1,4,3,5,20,20,20,1
Style: Sub,Mukta SemiBold,90,&H00FFFFFF,&H0,&H00151A10,&H80000000,0,0,0,0,100,100,0,0,1,4,2,5,20,20,20,1
[Events]
Format: Layer,Start,End,Style,Name,MarginL,MarginR,MarginV,Effect,Text
"""+"\n".join(ev)+"\n")
# --- audio
N=int(T[-1]*SR); vo=np.zeros((2,N));fx=np.zeros((2,N)); rng=np.random.default_rng(4)
def rd(f):
  w=wave.open(f);return np.frombuffer(w.readframes(w.getnframes()),np.int16).reshape(-1,2).T/32768
for i,s in enumerate(S[:11]):
  v=rd(f"v_{s[0]}.wav"); r=np.abs(v).max(0); act=v[:,r>.03]; v=v*(.11/np.sqrt((act**2).mean()))
  d=v[:,int(s[1]*SR):int(s[2]*SR)].copy(); k=int(.012*SR); d[:,:k]*=np.linspace(0,1,k); d[:,-k:]*=np.linspace(1,0,k)
  p=int(T[i]*SR); d=d[:,:N-p]; vo[:,p:p+d.shape[1]]+=d
def put(t,y,g,pan=0):
  p=max(0,int(t*SR)); y=y[:N-p]*g; fx[0,p:p+len(y)]+=y*(1-pan);fx[1,p:p+len(y)]+=y*(1+pan)
def band(d,f0,f1,env):  # swept filtered noise
  m=int(d*SR);y=rng.standard_normal(m);a=b=0.;o=np.zeros(m);f=np.geomspace(f0,f1,m)
  for q in range(m):
    c=2*np.sin(np.pi*f[q]/SR);h=y[q]-a-.6*b;b+=c*h;a+=c*b;o[q]=b
  o*=env(np.linspace(0,1,m));return o/np.abs(o).max()
wh=band(.5,400,4200,lambda u:np.sin(np.pi*u**1.4)**2); sw=band(.28,900,5000,lambda u:np.sin(np.pi*u)**2)
ris=band(1.0,300,6000,lambda u:u**2.2*np.minimum(1,(1-u)*25))
tt=lambda d:np.arange(int(d*SR))/SR
u=tt(.13);pop=np.sin(2*np.pi*(420*u+1900*u**2))*np.exp(-u*38)*np.minimum(1,u*600)
u=tt(.9);boom=np.sin(2*np.pi*(46*u+11*(1-np.exp(-u*14))))*np.exp(-u*5)*np.minimum(1,u*300)
def bell(f,d=1.8):
  u=tt(d);return sum(a*np.sin(2*np.pi*f*h*u)*np.exp(-u*k) for h,a,k in((1,1,2.6),(2.01,.45,4),(3.0,.2,6),(4.2,.1,9)))*np.minimum(1,u*400)
put(0,boom,.34)
for i,s in enumerate(S):
  if s[7]: put(T[i]-.3,wh,.15,.15*(-1)**i); put(T[i],boom,.14)
  elif i in(1,3,10): put(T[i]-.12,sw,.055)
  elif i: put(T[i]-.14,sw,.09)
for c in(1.9583,3.9583,6.0): put(T[6]+c-.3-.14,sw,.08)
t=M("a","कोलाजन!"); put(t-1.0,ris,.06); put(t,bell(1046.5),.10); put(t+.03,bell(1568),.06); put(t,boom,.2)
for p in pops: put(p,pop,.2)
for k,f in enumerate((1318.5,1568,2093)): put(T[8]+.08*k,bell(f,1.4),.045,(-.3,0,.3)[k])
# original warm end sting (only where nobody speaks)
def key(f,d):
  u=tt(d);return sum(np.sin(2*np.pi*f*h*u+.1*h)*np.exp(-u*(1.1+h*.9))/h**1.5 for h in range(1,7))*np.minimum(1,u*200)
def pad(f,d):
  u=tt(d);return sum(np.sin(2*np.pi*f*z*u) for z in(.997,1,1.004))/3*np.minimum(1,u*2.5)*np.minimum(1,(d-u)*1.2)
L=T[12]-E0
for f in(146.83,220,293.66,369.99): put(E0,pad(f,L),.045)
for k,f in enumerate((293.66,369.99,440,587.33,739.99,880)): put(E0+.05+k*.27,key(f,2.6),.085,(-.2,.2)[k%2])
put(E0+.05+6*.27,key(587.33,2),.1);put(E0+.05+6*.27,key(293.66,2),.1)
k=int(.35*SR);fx[:,-k:]*=np.linspace(1,0,k)
def wr(f,a):
  w=wave.open(f,"wb");w.setnchannels(2);w.setsampwidth(2);w.setframerate(SR);w.writeframes((np.clip(a,-1,1).T*32767).astype(np.int16).tobytes())
wr("vo.wav",vo);wr("fx.wav",fx)
# --- render
OUT=sys.argv[1]
p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(F),"-i","-","-i","vo.wav","-i","fx.wav","-filter_complex",
"[0:v]subtitles=x.ass:fontsdir=fonts,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p[v];[1:a]highpass=f=75,acompressor=threshold=-20dB:ratio=2.5:attack=8:release=120[vv];[vv][2:a]amix=2:normalize=0,loudnorm=I=-14:TP=-1.2:LRA=9,aresample=48000[a]",
"-map","[v]","-map","[a]","-c:v","libx264","-preset","veryfast","-crf","15","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-c:a","aac","-b:a","256k","-movflags","+faststart",OUT],stdin=subprocess.PIPE)
with ThreadPoolExecutor(4) as ex:
  for b0 in range(0,sum(n),16):
    for r in ex.map(frame,range(b0,min(sum(n),b0+16))): p.stdin.write(r)
p.stdin.close();print("rc",p.wait())
