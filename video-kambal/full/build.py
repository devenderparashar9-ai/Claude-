"""python build.py [last_scene]   env: CLIPS = Flow clips folder, STOCK = folder of <pexels id>.mp4   -> out/video.mp4"""
import sys,os,re,json,glob,subprocess,numpy as np,librosa,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
SR=48000;FPS=24;CL,ST=os.environ["CLIPS"],os.environ["STOCK"];LAST=int(sys.argv[1]) if len(sys.argv)>1 else 43
os.makedirs("out/s",exist_ok=True);rng=np.random.default_rng(33)
src=open("../build.py").read();exec(src[src.index("def tight"):src.index('os.makedirs("out"')])
src=open("../sound.py").read();exec(src[src.index("T=lambda"):src.index("v=np.zeros")])
PICK={10:90,25:90,35:90};MAP=json.load(open("clips.json"))
VIS={str(i):str(i) for i in range(1,5)}|{l.split("|")[0]:l.split("|")[1] for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"}
LATE={"F2","F4","F7","F9","F11","F16","F18","F20","F23"}                       # payoff is at the end of the clip
CARD={9:[(.72,"5 किलो = ₹900")],10:[(.3,"₹900 + ₹100 भाड़ा"),(.7,"= ₹1,000")],11:[(.75,"थोक भाव ₹1,200")],12:[(.05,"टैग ₹3,000"),(.45,"बिका ₹2,200")],13:[(.72,"बचत सिर्फ ₹200-300")],14:[(.6,"चाहिए ₹5 लाख, हैं ₹3 लाख")],20:[(.65,"बिक्री ₹7.5 लाख")],21:[(.1,"मुनाफा ₹1.5 लाख")],24:[(.35,"माल ₹10 लाख"),(.72,"उधार ₹6 लाख")],29:[(.08,"1,000 में से 400 बिके"),(.5,"₹6 लाख फंस गए")],30:[(.7,"अभी बाकी ₹2 लाख")],34:[(.05,"मुनाफा ₹0"),(.7,"उधार खत्म")],37:[(.7,"सिर्फ 300 कंबल")],40:[(.68,"1. उधार पर दांव नहीं")],41:[(.05,"2. थोड़ा-थोड़ा, बार-बार"),(.55,"3. दिसंबर में ही निकालो")]}
def ff(*a):return subprocess.run(["ffmpeg","-v","error","-y",*map(str,a)],check=True,capture_output=True).stdout
def bars(f):
    """widest black bars (top,bottom) seen in the clip, in 360p rows"""
    r=np.frombuffer(ff("-i",f,"-vf","scale=1:360,format=gray,fps=6","-f","rawvideo","-"),np.uint8).reshape(-1,360);r=r[r.max(1)>50]
    def edge(c):return next((k for k in range(45) if c[k]>20),0)
    a=[edge(c) for c in r];b=[edge(c[::-1]) for c in r];a=max(a,default=0);b=max(b,default=0);a=a or (b if b>8 else 0);return (a+2 if a>2 else 0),(b+2 if b>2 else 0)
S=[];t=0
for n in range(1,LAST+1):
    x,_=librosa.load(f"../audio/v{n}_5.wav" if n<5 else f"audio/v{n}_{PICK.get(n,5)}.wav",sr=SR);x=tight(x,SR);x=x*.085/np.sqrt(np.mean(x[np.abs(x)>.01]**2))
    lead=.3;tail={4:1.1,15:.9,21:.7,31:.9,32:.6,43:1.8}.get(n,.3);L=round((lead+len(x)/SR+tail)*FPS)/FPS
    v=VIS[str(n)];stock=v[0]=="S"
    if stock:i,o=re.match(r"S(\d+)@([\d.]+)",v).groups();f=f"{ST}/{i}.mp4";o=float(o)
    else:f=glob.glob(f"{CL}/{MAP[v]}*")[0];o=max(0,(8.04-L)*(1 if v in LATE or n==2 else .35 if n>4 else 0))
    raw=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",f]));o=min(o,max(0,raw-L-.05))
    S.append(dict(n=n,f=f,o=o,stock=stock,at=t,L=L,x=x,vo=t+lead,end=t+lead+len(x)/SR,slow=max(1,L/(raw-o-.04))));t+=L
D=t;print("duration",round(D,1),"slowed:",{s["n"]:round(s["slow"],2) for s in S if s["slow"]>1.01})
def shot(s):
    k=round(s["L"]*FPS);out=f"out/s/{s['n']:02d}.mp4";key=repr((s["f"],round(s["o"],3),k));kf=out[:-3]+"key"
    if os.path.exists(kf) and open(kf).read()==key:return
    slow=f"minterpolate=fps={FPS*s['slow']:.4f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts=N/{FPS}/TB," if s["slow"]>1.01 else ""
    if s["stock"]:pre="";sharp="";slow=f"setpts=PTS*{s['slow']:.4f}," if slow else ""
    else:
        a,b=bars(s["f"]);h=360-a-b;pre=f"crop=trunc({h}*16/9/2)*2:{h//2*2}:(iw-ow)/2:{a}," if a+b else "";sharp="unsharp=5:5:0.4,"
    ff("-ss",s["o"],"-i",s["f"],"-an","-vf",f"{slow}{pre}scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{sharp}fps={FPS},tpad=stop_mode=clone:stop=6,setsar=1,format=yuv420p","-frames:v",k,"-c:v","libx264","-preset","veryfast","-crf",13,out);open(kf,"w").write(key)
with ThreadPoolExecutor(4) as p:list(p.map(shot,S))
# ---------- sound
N=int(D*SR);v,fx,mus,amb=(np.zeros(N) for _ in range(4))
def track(f,o,L):
    try:a=np.frombuffer(ff("-ss",o,"-t",L,"-i",f,"-vn","-ac","1","-ar",SR,"-f","f32le","-"),np.float32).copy()
    except subprocess.CalledProcessError:a=np.zeros(0)
    return a
room=track(S[1]["f"],0,8)
for s in S:
    add(v,s["x"],s["vo"]);a=track(s["f"],s["o"],s["L"]);g=.012
    if s["stock"] or len(a)<SR or np.sqrt(np.mean(a**2))<1e-4:a=room;g=.008
    while len(a)<s["L"]*SR:a=np.concatenate([a,a[::-1]])
    a=np.clip(a[:int(s["L"]*SR)],-.25,.25);a=a*g/np.sqrt(np.mean(a**2)+1e-9);a=np.clip(a,-.12,.12);k=int(.1*SR);a[:k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k);add(amb,a,s["at"])
    if s["n"]>1 and (s["stock"] or s["n"] in(2,3,4,5,18,24,33,37)):add(fx,whoosh(.45),s["at"]-.24,.10)
    if s["n"] in(1,4,24,29):add(fx,boom(),s["at"],.35)
def phrase(at,d,notes,g,low=(38,45)):
    add(mus,drone(list(low),d),at,g);[add(mus,piano(m),at+q,g*.8) for q,m in notes if q<d]
def bed(at,d,g,sc,step):
    """light plucked bed, only under stock b-roll"""
    b=np.zeros(int((d+1)*SR));i=0
    while i*step<d-.3:add(b,piano(sc[(i*3+i//4)%len(sc)],1.4),i*step,.8 if i%4==0 else .45);i+=1
    k=np.arange(len(b))/SR;add(mus,b*np.minimum(1,k/.3)*np.clip((d+.6-k)/.8,0,1),at,g)
by={s["n"]:s for s in S};phrase(0,by[1]["L"]+.4,[(.2,62),(1.7,65),(3.2,64),(4.7,57),(6.2,60)],.09)
for a,b,sc,st in((7,8,[62,65,69,72,74],.3),(11,12,[60,64,67,69,72],.3),(16,16,[57,64,69,71],.36),(20,20,[64,67,71,74,76],.27),(25,28,[50,57,60,62],.55),(34,34,[60,65,69,72],.36),(36,36,[62,65,69,74],.32),(40,42,[60,64,67,72,74],.33)):
    if a in by:bed(by[a]["at"],by[min(b,LAST)]["at"]+by[min(b,LAST)]["L"]-by[a]["at"],.045,sc,st)
if 43 in by:e=by[43]["end"];phrase(e-2,D-e+2,[(.1,57),(1.2,60),(2.2,62),(3,65)],.09)
A=[]
for s in S:
    q=CARD.get(s["n"],[])
    for i,(r,txt) in enumerate(q):
        z=s["x"].size/SR;a=s["vo"]+z*r;b=s["vo"]+z*q[i+1][0] if i+1<len(q) else s["at"]+s["L"]-.08;A.append((a,b,txt));add(fx,ding(),a,.07)
tc=lambda q:f"{int(q//3600)}:{int(q//60%60):02d}:{q%60:05.2f}"
open("out/cards.ass","w",encoding="utf8").write("[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: C,Baloo 2,150,&H00FFFFFF,&H0036128C,&H0036128C,1,3,20,0,1,90,90,80\n[Events]\nFormat: Layer,Start,End,Style,Text\n"+"".join(f"Dialogue: 0,{tc(a)},{tc(b)},C,{{\\fad(120,100)\\fscx70\\fscy70\\t(0,140,\\fscx100\\fscy100)}}{x}\n" for a,b,x in A))
env=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"));duck=1/(1+np.clip(env/.05,0,1)*1.3);w=np.minimum(1,(N-np.arange(N))/SR/.8);m=v+fx+(mus+amb)*duck;d=lambda n:np.concatenate([np.zeros(n),mus[:-n]])*duck*.35
sf.write("out/raw.wav",np.stack([(m+d(530))*w,(m+d(790))*w],1).astype(np.float32),SR,subtype="FLOAT")
ff("-i","out/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar",SR,"out/mix.wav")
open("out/l.txt","w").write("".join(f"file s/{s['n']:02d}.mp4\n" for s in S))
ff("-f","concat","-i","out/l.txt","-i","out/mix.wav","-vf",f"ass=out/cards.ass:fontsdir=../fonts,fade=out:st={D-.6:.3f}:d=0.6","-c:v","libx264","-preset","veryfast","-crf",17,"-c:a","aac","-b:a","256k","-t",D,"-movflags","+faststart","out/video.mp4")
json.dump([dict(n=s["n"],at=round(s["at"],2),L=round(s["L"],2)) for s in S],open("out/times.json","w"));print("DONE")
