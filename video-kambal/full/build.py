"""python build.py            env: CLIPS = original Flow clips (sound), HD = sharpened clips, STOCK = <pexels id>.mp4   -> out/video.mp4
python build.py plan        only prints the scene times"""
import sys,os,re,json,glob,itertools,subprocess,numpy as np,librosa,soundfile as sf
from concurrent.futures import ThreadPoolExecutor
SR=48000;FPS=24;CL,HD,ST=(os.environ[k] for k in("CLIPS","HD","STOCK"));os.makedirs("out/s",exist_ok=True);rng=np.random.default_rng(33)
src=open("../build.py").read();exec(src[src.index("def tight"):src.index('os.makedirs("out"')])
src=open("../sound.py").read();exec(src[src.index("T=lambda"):src.index("v=np.zeros")])
PICK={10:90,25:90,35:90};MAP=json.load(open("clips.json"));W={}
for f in sorted(glob.glob("out/w[0-9]*.json"),key=len):W|=json.load(open(f))
VIS={str(i):str(i) for i in range(1,5)}|{l.split("|")[0]:l.split("|")[1] for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"}
LINE={i+1:l.strip().split("|")[1] for i,l in enumerate(open("../script.txt",encoding="utf8"))}|{int(l.split("|")[0]):l.strip().split("|")[3] for l in open("script.txt",encoding="utf8") if "|" in l and l[0]!="#"}
TIED="में पर की के का को ने से है हैं हो सा लाख हज़ार सौ वालों".split()   # words that must not start a caption line
STOP={}                                                              # word numbers after which the speaker pauses
for n,l in LINE.items():
    STOP[n]=set();i=-1
    for w in l.replace("..."," ... ").split():
        if w=="...":STOP[n].add(i)
        else:
            i+=1
            if w[-1] in ",.!?।":STOP[n].add(i)
LATE={"2","F2","F4","F7","F9","F11","F16","F18","F20","F23"}          # payoff is at the end of the clip
# scene -> [visual@start, (word that triggers the cut, visual@start), ...]; "+" = same shot, punched in
CUTS={1:["1@0",("गोदाम","+")],2:["2@2",("शोरूम","+")],3:["3@.4",("उसने","+")],4:["4@.3",("क्योंकि","+")],5:["F1@.6",("छोटे","+")],6:["F2",("दिमाग","+")],
7:["S18378361@3",("शहर,","2@.4")],8:["S10628544@20",("पूरे","S26569047@2")],9:["F3@.2",("पांच","+")],10:["F4",("यानी","+")],11:["S16177622@0",("थोक","F3@4.6")],
12:["F2@1",("छूट","S31593748@1")],13:["F5@0",("सब","+")],14:["F6@.2",("पर","+")],16:["S30104770@1",("विजय","S30104783@4")],17:["F8@.2",("रात","+")],19:["F10@.2",("एक-एक","+")],
20:["3@4.2",("साढ़े","S15534764@0")],22:["F12@.4",("दोस्त","+")],23:["F13@.3",("विजय","+")],24:["F14@.4",("छह","+")],25:["S29625844@4",("किराए","F15@0")],26:["S13427511@1",("मौसम","1@3.6")],
27:["S4184908@0",("फरवरी","S31048591@2")],28:["S15459707@0",("फिर","F8@5")],29:["F15@.3",("छह","+")],30:["F16",("दो","+")],33:["F19@.3",("हज़ार","+")],35:["F20",("तीन","+")],
36:["S31485217@1",("होटल","F20@5.2")],37:["F21@.3",("सीज़न","+")],38:["F22@.3",("हफ्ते","+")],39:["F23",("और","+")],40:["S12544665@6",("पहली,","F14@3.4")],
41:["F22@1.5",("तीसरी,","F10@2.6")],42:["3@3",("किसी","3@4.5"),("डुबो","F15@4.4"),("फर्क","F4@.2")]}
TITLE={5:("90 दिन की ठंड","कंबल के धंधे का पूरा सच"),14:("पहला साल","500 कंबल का दांव"),24:("दूसरा साल","अब सीधे 1,000 कंबल"),37:("तीसरा साल","नया तरीका"),40:("3 बातें","सीज़न का धंधा करने से पहले")}
# number cards: (word, text, g = good / b = bad / n = neutral)
CARD={2:[("नौ","₹900","n"),("तीन","₹900 → ₹3,000","g")],6:[("तीन","₹3,000?","n")],8:[("तीन","रोज़ 3,000 टन","n")],9:[("पांच","5 किलो = ₹900","n")],10:[("सौ","₹900 + ₹100 भाड़ा","n"),("एक","= ₹1,000","g")],11:[("बारह","थोक भाव ₹1,200","n")],
12:[("तीन","टैग ₹3,000","n"),("बाईस","बिका ₹2,200","g")],13:[("मुश्किल","बचत ₹200-300","b")],14:[("पंद्रह","बेचूंगा ₹1,500","n"),("पांच","चाहिए ₹5 लाख, हैं ₹3 लाख","b")],16:[("पांच","500 कंबल","n")],19:[("चालीस-चालीस","1 दिन = 40 कंबल","g")],20:[("साढ़े","बिक्री ₹7.5 लाख","g")],21:[("डेढ़","मुनाफा ₹1.5 लाख","g")],
24:[("हज़ार","1,000 कंबल","n"),("दस","माल ₹10 लाख","n"),("छह","उधार ₹6 लाख","b")],27:[("पंद्रह","ठंड: सिर्फ 15 दिन","b")],29:[("हज़ार","1,000 में से 400 बिके","n"),("छह","₹6 लाख फंस गए","b")],30:[("दो","अभी बाकी ₹2 लाख","b")],34:[("मुनाफा,","मुनाफा ₹0","b"),("उधार","उधार खत्म","g")],35:[("तीन","300 कंबल निकले","g")],
37:[("तीन","सिर्फ 300 कंबल","g")],39:[("उधार","उधार ₹0","g")],40:[("पहली,","1. उधार पर दांव नहीं","n")],41:[("दूसरी,","2. थोड़ा-थोड़ा, बार-बार","n"),("तीसरी,","3. दिसंबर में ही निकालो","n")],43:[("हज़ार","1,000 या 300?","n"),("चैनल","Subscribe करो","g")]}
def ff(*a):return subprocess.run(["ffmpeg","-v","error","-y",*map(str,a)],check=True,capture_output=True).stdout
def when(n,w,after=0):
    c=re.sub(r"[,.!?।]","",w)
    for t in W[str(n)]:
        if t[1]>=after and (t[0]==w or re.sub(r"[,.!?।]","",t[0])==c):return t[1]
    raise SystemExit(f"scene {n}: word {w} not found")
def src_of(v):
    """visual -> (picture file, sound file, start or None, stock?)"""
    v,_,o=v.partition("@");o=float(o) if o else None
    if v[0]=="S":return f"{ST}/{v[1:]}.mp4",f"{ST}/{v[1:]}.mp4",o,True,v
    return f"{HD}/{MAP[v]}.mp4",glob.glob(f"{CL}/{MAP[v]}*")[0],o,False,v
S=[];C=[];t=0
for n in range(1,44):
    x,_=librosa.load(f"../audio/v{n}_5.wav" if n<5 else f"audio/v{n}_{PICK.get(n,5)}.wav",sr=SR);x=tight(x,SR);x=x*.085/np.sqrt(np.mean(x[np.abs(x)>.01]**2))
    lead=1.75 if n in TITLE else .3;tail={4:.8,15:.9,21:.7,31:.9,32:.6,42:.5,43:2.2}.get(n,.3);L=round((lead+len(x)/SR+tail)*FPS)/FPS
    s=dict(n=n,at=t,L=L,x=x,vo=t+lead,end=t+lead+len(x)/SR);S.append(s)
    q=CUTS.get(n,[VIS[str(n)]]);q=[(0,q[0])]+[(round((lead+max(.4,when(n,w,i*.3))-.08)*FPS)/FPS,v) for i,(w,v) in enumerate(q[1:])]
    base=None
    for i,(a,v) in enumerate(q):
        b=q[i+1][0] if i+1<len(q) else L;p=0
        if v=="+":f,snd,o0,stock,name,a0,slow=base;p=1;o=o0+(a-a0)/slow
        else:
            f,snd,o,stock,name=src_of(v);end=next((q[j][0] for j in range(i+1,len(q)) if q[j][1]!="+"),L)-a
            raw=float(subprocess.check_output(["ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",snd]))-.08
            if o is None:o=max(0,raw-end) if name in LATE else 0
            if raw-o<end and not stock:o=max(0,raw-end)
            slow=max(1,end/(raw-o));base=(f,snd,o,stock,name,a,slow)
        C.append(dict(n=n,i=i,f=f,snd=snd,o=o,stock=stock,name=name,at=t+a,L=b-a,p=p,slow=slow))
    t+=L
D=t;print("duration",round(D,1),"slowed:",[(c["n"],c["name"],round(c["slow"],2)) for c in C if c["slow"]>1.01]);json.dump([dict(n=s["n"],at=round(s["at"],2),L=round(s["L"],2)) for s in S],open("out/times.json","w"))
if "plan" in sys.argv:raise SystemExit
def bars(f):
    r=np.frombuffer(ff("-i",f,"-vf","scale=1:360,format=gray,fps=6","-f","rawvideo","-"),np.uint8).reshape(-1,360);r=r[r.max(1)>50]
    def edge(c):return next((k for k in range(45) if c[k]>20),0)
    a=max((edge(c) for c in r),default=0);b=max((edge(c[::-1]) for c in r),default=0);a=a or (b if b>8 else 0);return (a+2 if a>2 else 0),(b+2 if b>2 else 0)
def shot(c):
    k=round((c["at"]+c["L"])*FPS)-round(c["at"]*FPS);out=f"out/s/{c['n']:02d}_{c['i']}.mp4";key=repr((c["f"],round(c["o"],3),k,c["p"],round(c["slow"],3),"g2"));kf=out[:-3]+"key"
    if os.path.exists(kf) and open(kf).read()==key:return
    sl=c["slow"]>1.01;pre=""
    slow=f"minterpolate=fps={FPS*c['slow']:.4f}:mi_mode=mci:mc_mode=aobmc:vsbmc=1,setpts=N/{FPS}/TB," if sl and not c["stock"] else f"setpts=PTS*{c['slow']:.4f}," if sl else ""
    if not c["stock"]:
        a,b=bars(c["snd"])
        if a+b:h=(360-a-b)/360;pre=f"crop=iw*{h:.5f}:ih*{h:.5f}:(iw-ow)/2:ih*{a/360:.5f},"
    if c["p"]:pre+="crop=iw/1.14:ih/1.14:(iw-ow)/2:(ih-oh)*.3,"
    grade="colorbalance=rm=.03:bm=-.04:rh=.02:bh=-.03,eq=contrast=1.05:saturation=.94" if c["stock"] else "eq=contrast=1.05:saturation=1.07"
    ff("-ss",f"{c['o']:.3f}","-t",f"{c['L']/c['slow']+.5:.3f}","-i",c["f"],"-an","-vf",f"{slow}{pre}scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,{grade},vignette=PI/6,fps={FPS},tpad=stop_mode=clone:stop=12,setsar=1,format=yuv420p","-frames:v",k,"-c:v","libx264","-preset","veryfast","-crf",13,out);open(kf,"w").write(key)
# ---------- captions, cards, titles
tc=lambda q:f"{int(q//3600)}:{int(q//60%60):02d}:{q%60:05.2f}"
E=[];ev=lambda l,a,b,st,x:E.append(f"Dialogue: {l},{tc(a)},{tc(b)},{st},{x}")
clean=lambda w:re.sub(r"[,.।]+$","",w)
for s in S:
    w=W[str(s["n"])];size=lambda z:sum(len(q[0])+1 for q in z)-1;seg=[[]]
    for i,q in enumerate(w):
        seg[-1].append(q)
        if i in STOP[s["n"]]:seg.append([])
    seg=[z for z in seg if z];g=[]
    for i in range(len(seg)-1):                                      # a flash of one word joins the next phrase
        if len(seg[i])==1 and seg[i+1][0][1]-seg[i][0][1]<.4 and size(seg[i])+size(seg[i+1])<=24:seg[i+1]=seg[i]+seg[i+1];seg[i]=[]
    for z in filter(None,seg):                                       # even lines, never an orphan word
        k=-(-size(z)//25);best=min(itertools.combinations(range(1,len(z)),k-1),key=lambda c:max(size(z[p:q]) for p,q in zip((0,)+c,c+(len(z),)))+sum(7*(z[p][0] in TIED) for p in c))
        g+=[z[p:q] for p,q in zip((0,)+best,best+(len(z),))]
    for i,z in enumerate(g):
        end=g[i+1][0][1] if i+1<len(g) else z[-1][2]+.3
        if end-z[-1][2]>.7:end=z[-1][2]+.35
        for j in range(len(z)):
            a=s["vo"]+z[j][1];b=s["vo"]+(z[j+1][1] if j+1<len(z) else end)
            if b-a<.02:continue
            ev(3,a,b,"Cap"," ".join(("{\\c&H00D8FF&}"+clean(q[0])+"{\\c&HFFFFFF&}") if k==j else clean(q[0]) for k,q in enumerate(z)))
CS=[]
for s in S:
    q=CARD.get(s["n"],[]);u=0;ts=[]
    for w,x,k in q:u=when(s["n"],w,u);ts.append(s["vo"]+u);u+=.05
    for i,(w,x,k) in enumerate(q):
        a=ts[i];b=min(ts[i+1] if i+1<len(q) else s["at"]+s["L"]-.05,a+4.2);CS.append((a,k));col={"g":"&H2F7A12&","b":"&H1C10C8&","n":"&H1E1A18&"}[k]
        ev(2,a,b,"Card",f"{{\\3c{col}\\4c{col}\\fad(60,90)\\fscx55\\fscy55\\t(0,110,\\fscx108\\fscy108)\\t(110,190,\\fscx100\\fscy100)}}{x}")
for s in S:
    if s["n"] in TITLE:
        a=s["at"];x,y=TITLE[s["n"]];ev(0,a,a+1.65,"Box","{\\an7\\pos(0,0)\\1a&H48&\\fad(120,220)\\p1}m 0 0 l 1920 0 1920 1080 0 1080")
        ev(1,a+.12,a+1.6,"Title",f"{{\\pos(960,590)\\fad(80,160)\\fscx80\\fscy80\\t(0,160,\\fscx104\\fscy104)\\t(160,1500,\\fscx110\\fscy110)}}{x}");ev(1,a+.4,a+1.6,"Sub",f"{{\\pos(960,720)\\fad(140,160)}}{y}")
for n in(3,18,33):a=S[n-1]["at"];ev(5,a-.02,a+.22,"Box","{\\an7\\pos(0,0)\\1c&HFFFFFF&\\1a&H30&\\fad(0,200)\\p1}m 0 0 l 1920 0 1920 1080 0 1080")
F="Baloo Kambal";open("out/cards.ass","w",encoding="utf8").write(f"""[Script Info]
PlayResX: 1920
PlayResY: 1080
[V4+ Styles]
Format: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV
Style: Cap,{F},168,&H00FFFFFF,&H00100A0A,&H80000000,1,9,3,2,60,60,20
Style: Card,{F},150,&H00FFFFFF,&H001E1A18,&H001E1A18,3,22,0,7,90,90,70
Style: Title,{F},290,&H0000D8FF,&H00100A0A,&H80000000,1,9,5,2,60,60,0
Style: Sub,{F},120,&H00FFFFFF,&H00100A0A,&H80000000,1,6,3,2,60,60,0
Style: Box,{F},20,&H00000000,&H00000000,&H00000000,1,0,0,7,0,0,0
[Events]
Format: Layer,Start,End,Style,Text
"""+"\n".join(E)+"\n")
if "ass" in sys.argv:raise SystemExit
if "sound" not in sys.argv:
    with ThreadPoolExecutor(4) as p:list(p.map(shot,C))
# ---------- sound
N=int(D*SR);v,fx,mus,amb=(np.zeros(N) for _ in range(4))
def track(f,o,L):
    try:return np.frombuffer(ff("-ss",f"{o:.3f}","-t",f"{L:.3f}","-i",f,"-vn","-ac","1","-ar",SR,"-f","f32le","-"),np.float32).copy()
    except subprocess.CalledProcessError:return np.zeros(0)
def env(d,a=.05,r=.2):t=T(d);return np.minimum(1,t/a)*np.minimum(1,(d-t)/r)
def cash(d):
    x=np.zeros(int(d*SR));i=0
    while i<d-.05:add(x,noise(.03,1800,9000)*np.exp(-T(.03)*120),i,.6+.4*rng.random());i+=.075
    return x*env(d)
def loom(d):
    x=np.zeros(int(d*SR));i=0;k=0
    while i<d-.15:add(x,noise(.12,150 if k%2 else 500,2600)*np.exp(-T(.12)*38),i,1 if k%2 else .6);i+=.21;k+=1
    return x*env(d)
def truck(d):t=T(d);return (noise(d,35,170)*.8+np.sign(np.sin(2*np.pi*27*t))*.05)*np.sin(np.pi*np.clip(t/d,0,1))**.7
def wind(d):t=T(d);return noise(d,180,850)*(.6+.4*np.sin(2*np.pi*.3*t))*env(d,.5,.5)
def riser(d=1.3):t=T(d);return noise(d,500,7000)*(t/d)**3+.4*np.sin(2*np.pi*(180*t+260*t*t/d))*(t/d)**3
def heart():
    x=np.zeros(int(.5*SR));b=lambda:np.sin(2*np.pi*48*T(.16))*np.exp(-T(.16)*22);add(x,b(),0);add(x,b(),.2,.7);return x
def tick():t=T(.05);return (np.sin(2*np.pi*2300*t)+.5*np.sin(2*np.pi*3900*t))*np.exp(-t*130)
def pop():t=T(.14);return np.sin(2*np.pi*(420*t+1500*t*t))*np.exp(-t*24)
def coin():t=T(.8);return sum(np.sin(2*np.pi*f*t)*np.exp(-t*8) for f in(1975,2637,3951))/3
def ringup():x=np.zeros(int(1.1*SR));add(x,noise(.05,1500,8000)*np.exp(-T(.05)*70),0,.8);add(x,coin(),.07);return x
market=track(glob.glob(f"{CL}/{MAP['2']}*")[0],0,8)
SPEC={"S10628544":(loom,.05),"S26569047":(loom,.05),"S31593748":(cash,.06),"S15534764":(cash,.05),"S15534571":(cash,.05),"S30104770":(truck,.16),"S30104783":(truck,.16),"F17":(wind,.05),"F18":(wind,.03)}
for c in C:
    g=1.0
    if c["stock"]:a=market;g=.8
    else:a=track(c["snd"],c["o"],c["L"])
    if c["name"] in("F10",):g=.22                                     # that clip has a voice of its own
    if len(a)<100:a=market;g=.8
    while len(a)<c["L"]*SR:a=np.concatenate([a,a[::-1]])
    a=a[:int(c["L"]*SR)]*g;r=np.sqrt(np.convolve(a**2,np.ones(2400)/2400,"same"))+1e-6;a=a*np.minimum(1,.06/r)*1.15;k=int(.05*SR);a[:k]*=np.linspace(0,1,k);a[-k:]*=np.linspace(1,0,k);add(amb,a,c["at"])
    if c["name"] in SPEC and not c["p"]:h,q=SPEC[c["name"]];add(amb,h(c["L"]),c["at"],q)
    if c["at"]>1:
        if c["p"]:add(fx,whoosh(.28),c["at"]-.16,.05)
        else:add(fx,whoosh(.45),c["at"]-.24,.10)
by={s["n"]:s for s in S}
for n in TITLE:add(fx,riser(),max(0,by[n]["at"]-1.25),.07);add(fx,boom(),by[n]["at"]+.1,.42);add(fx,whoosh(.4),by[n]["at"]+.3,.08)
for n in(1,4,29,31):add(fx,boom(),by[n]["at"],.32)
add(fx,riser(),by[29]["at"]-1.25,.06)
for a,k in CS:
    add(fx,pop(),a,.09)
    if k=="g":add(fx,ringup(),a+.04,.08)
    if k=="b":add(fx,boom(1.1),a,.30)
for n in(17,30):
    s=by[n];a=s["at"]+s["L"]*.45
    while a<s["at"]+s["L"]-.5:add(fx,heart(),a,.22);a+=1.0
a=by[26]["at"]+.2
while a<by[26]["at"]+by[26]["L"]-.2:add(fx,tick(),a,.05);a+=.5
def phrase(at,d,notes,g,low=(38,45)):add(mus,drone(list(low),d),at,g);[add(mus,piano(m),at+q,g*.8) for q,m in notes if q<d]
def bed(at,d,g,sc,step):
    b=np.zeros(int((d+1)*SR));i=0
    while i*step<d-.3:
        add(b,piano(sc[(i*3+i//4)%len(sc)],1.4),i*step,.8 if i%4==0 else .45)
        if i%4==0:add(b,np.sin(2*np.pi*55*T(.18))*np.exp(-T(.18)*16),i*step,.7)
        i+=1
    k=np.arange(len(b))/SR;add(mus,b*np.minimum(1,k/.3)*np.clip((d+.6-k)/.8,0,1),at,g)
phrase(0,by[5]["at"]+.3,[(.2,62),(1.7,65),(3.2,64),(4.7,57),(6.2,60),(8.3,62),(10.2,65),(12.2,67),(14.2,64),(16.4,62),(18.4,69),(20.4,67),(22.6,65),(24.8,60),(27,57),(29,62)],.07)
for n,ch in((5,(62,65,69)),(14,(60,64,67)),(24,(57,60,63)),(37,(62,66,69)),(40,(60,64,67))):phrase(by[n]["at"],2.1,[(.1+.13*i,m) for i,m in enumerate(ch)],.13)
for a,b,sc,st in((7,8,[62,65,69,72,74],.3),(11,12,[60,64,67,69,72],.3),(16,16,[57,64,69,71],.36),(20,20,[64,67,71,74,76],.27),(25,28,[50,57,60,62],.55),(34,34,[60,65,69,72],.36),(36,36,[62,65,69,74],.32),(42,42,[60,64,67,72,74],.36)):bed(by[a]["at"],by[b]["at"]+by[b]["L"]-by[a]["at"],.045,sc,st)
e=by[43]["end"];phrase(e-2,D-e+2,[(.1,57),(1.2,60),(2.2,62),(3,65)],.09)
en=np.sqrt(np.convolve(v**2,np.ones(4800)/4800,"same"))
for s in S:add(v,s["x"],s["vo"])
en=np.sqrt(np.convolve(v**2,np.ones(9600)/9600,"same"));duck=1/(1+np.clip(en/.05,0,1)*1.4);w=np.minimum(1,(N-np.arange(N))/SR/.8);m=v+fx*(.55+.45*duck)+(mus+amb)*duck;d=lambda n:np.concatenate([np.zeros(n),mus[:-n]])*duck*.35
sf.write("out/raw.wav",np.stack([(m+d(530))*w,(m+d(790))*w],1).astype(np.float32),SR,subtype="FLOAT")
ff("-i","out/raw.wav","-af","loudnorm=I=-14:TP=-1.5:LRA=11","-ar",SR,"out/mix.wav")
if "sound" in sys.argv:raise SystemExit
open("out/l.txt","w").write("".join(f"file s/{c['n']:02d}_{c['i']}.mp4\n" for c in C))
ff("-f","concat","-i","out/l.txt","-i","out/mix.wav","-vf",f"ass=out/cards.ass:fontsdir=../fonts,fade=out:st={D-.6:.3f}:d=0.6","-c:v","libx264","-preset","veryfast","-crf",17,"-c:a","aac","-b:a","320k","-t",D,"-movflags","+faststart","out/video.mp4");print("DONE")
