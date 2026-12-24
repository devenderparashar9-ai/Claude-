"""Panipat documentary: renders shots with animated graphics in parallel, then mixes audio.
usage: build.py WORKDIR [stills]"""
import sys,os,subprocess,json,numpy as np
from multiprocessing import Pool
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,30
D=sys.argv[1]; OUT=D+"/seg"; os.makedirs(OUT,exist_ok=True)
OA,OB,END=0.5,54.5,268.4          # narration A / B offsets, total length
G_={'war':"eq=contrast=1.18:brightness=0.0:saturation=0.25,colorbalance=rs=.18:gs=.02:bs=-.15:rm=.10:bm=-.08,vignette=PI/5",
    'dark':"eq=contrast=1.08:brightness=-0.02:saturation=0.45,vignette=PI/5",
    'n':"eq=contrast=1.06:saturation=1.10,vignette=PI/6"}
A=lambda t:OA+t
B=lambda t:OB+t
# start, clip, source-in, grade, zoom crop (scale, cx, cy)
S=[(0,'p31794185',4,'war'),(A(2.6),'c_galloping-horses-b',8.5,'war',(1.5,.35,.75)),(A(4.4),'9466657',10.5,'war',(1.7,.42,.62)),
(A(7),'c_galloping-horses-b',10.6,'war',(1.35,.6,.8)),(A(10.95),'p9466535',5,'war',(2.0,.80,.80)),(A(14.2),'9466657',13,'war',(1.8,.86,.45)),
(A(17.75),'p31794185',12,'dark'),(A(20.8),'p36637658',2,'war'),(A(25),'c_mathura-bazaar-uep',2,'n'),(A(27),'c_indian-pedestrians',3,'n'),
(A(29.1),'9466657',2.5,'war',(1.6,.45,.80)),(A(31.75),'10452020',1,'n'),(A(34.1),'29904000',4,'n'),(A(35.65),'10391545',6,'n'),(A(37),'p36637658',7,'dark'),
(A(38.6),'31580815',5,'n'),(A(40.8),'5116403',.5,'n'),(A(43.3),'p29208174',1,'n',(1.25,.5,.9)),(A(46),'31580822',.3,'n'),(A(48.25),'31580815',11,'dark'),
(A(51.0),'p31794185',4,'war'),
(B(0),'35907902',5,'n'),(B(3.4),'c_browsing-in-a-fash',3,'n'),(B(5.2),'p6120775',20,'n'),(B(6.8),'c_picking-out-a-shir',4,'n'),(B(8.8),'8581134',1,'n'),(B(10.9),'6893823',1,'n'),(B(12.5),'6893197',2,'n'),
(B(14.1),'29904000',10,'n'),(B(17.1),'10391545',14,'n'),(B(20.1),'10452020',4.5,'n'),(B(23),'35907902',30,'n'),(B(26.4),'30850338',2,'n'),(B(28.4),'30850338',11,'n',(1.25,.45,.5)),(B(29.5),'30701317',9,'n'),
(B(30.8),'9466657',11,'war',(1.7,.42,.62)),(B(34),'31580815',1,'n'),(B(37.1),'31580822',1,'n'),(B(40.2),'5116403',2,'n'),(B(44),'31580815',8,'n'),
(B(48.9),'32244740',.5,'n'),(B(50.8),'31657636',1,'n'),(B(52.6),'35897327',1,'n'),(B(53.5),'6961718',2,'n'),(B(54.4),'7131554',2,'n'),(B(55.65),'c_mathura-bazaar-uep',6,'n'),
(B(58.7),'30183205',.5,'n'),(B(61.85),'7764685',1,'n'),(B(63.3),'6459985',4,'n'),(B(64.7),'35286259',1,'n'),(B(67.4),'26569048',2,'n'),(B(69.4),'35469651',1,'n'),(B(71.7),'32244742',1,'n'),
(B(73.2),'31370996',1,'n'),(B(76.4),'30183333',1,'n'),(B(80.1),'32244742',7,'n'),(B(82.8),'32244740',2.5,'dark'),(B(85.4),'30183333',5.5,'n'),(B(87.6),'7131554',10,'n'),(B(90.3),'p31794185',1,'n'),(B(94),'35286259',6,'n'),
(B(97),'32243781',.5,'n'),(B(99.3),'31369405',2,'n'),(B(104.3),'31369729',2,'n'),(B(108.9),'35469651',5.5,'n'),(B(112),'26569048',12,'n'),(B(115.1),'10452020',2,'n'),(B(119),'8580921',2,'n'),(B(123.2),'29904000',30,'n'),(B(125.6),'7131554',17,'n'),
(B(128.3),'31369728',1,'n'),(B(131.8),'32243768',.5,'n'),(B(134.2),'p31794185',5,'war'),(B(137.5),'p41308707',7.5,'dark'),(B(141.1),'35286259',3,'dark'),(B(145),'p36637658',1,'dark'),(B(148),'p31794185',9,'dark'),
(B(155.6),'p41308707',13,'dark'),(B(158.1),'3736777',1,'dark'),(B(161),'4855723',2,'dark'),(B(163.9),'32504650',5,'dark'),(B(167.6),'5579748',3,'n'),(B(172.1),'30183205',1.5,'dark'),
(B(177.4),'31580815',9,'dark'),(B(181.5),'32504650',25,'dark'),(B(184.2),'35469651',9,'n'),(B(187.3),'31369729',7,'n'),(B(191.3),'31369405',10,'n'),(B(193.6),'31369728',4.5,'n'),(B(197.3),'8580921',8,'n'),(B(199.7),'8581134',8,'n'),
(B(201.8),'29726641',30,'n'),(B(205.1),'7131554',2,'n'),(B(209.5),'31580815',2,'dark')]
F=lambda n,s:ImageFont.truetype(f"{D}/fonts/{n}",s)
AN='Anton-Regular.ttf'
RED,YEL,WHT,BLK=(208,16,28),(255,214,0),(255,255,255),(14,14,14)
def crop(im):
    b=im.getbbox(); return im.crop(b),b
def slam(txt,sub=None,size=230,color=WHT,box=None,cy=540,subc=YEL):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); f=F(AN,size)
    while d.textlength(txt,font=f)>1700: size-=8; f=F(AN,size)
    b=d.textbbox((W/2,cy),txt,font=f,anchor='mm')
    if box: d.rectangle([b[0]-44,b[1]-34,b[2]+44,b[3]+34],fill=box+(240,))
    else: d.text((W/2+8,cy+10),txt,font=f,anchor='mm',fill=(0,0,0,190))
    d.text((W/2,cy),txt,font=f,anchor='mm',fill=color)
    if sub:
        g=F(AN,68); y=b[3]+(110 if box else 85); s=d.textbbox((W/2,y),sub,font=g,anchor='mm')
        d.rectangle([s[0]-26,s[1]-18,s[2]+26,s[3]+18],fill=subc+(255,)); d.text((W/2,y),sub,font=g,anchor='mm',fill=BLK if subc==YEL else WHT)
    return im
def fact(tag,lines,src=None):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); f=F(AN,66); n=len(lines); h=n*98+56; y0=985-h
    wd=max(sum(d.textlength(t,font=f) for t,_ in l)+36*len(l) for l in lines)+110
    x0=(W-wd)/2; d.rectangle([x0,y0,x0+wd,y0+h],fill=BLK+(225,))
    for i,l in enumerate(lines):
        x=(W-sum(d.textlength(t,font=f)+36 for t,_ in l))/2; y=y0+42+i*98
        for t,hl in l:
            w=d.textlength(t,font=f)+36
            if hl: d.rectangle([x+2,y-2,x+w-2,y+84],fill=RED+(255,))
            d.text((x+18,y+41),t,font=f,anchor='lm',fill=WHT); x+=w
    g=F(AN,50); w=d.textlength(tag,font=g)+52; d.rectangle([(W-w)/2,y0-52,(W+w)/2,y0+20],fill=YEL+(255,)); d.text((W/2,y0-17),tag,font=g,anchor='mm',fill=BLK)
    if src: d.text((x0+wd,1008),"Source: "+src,font=F('Mukta-ExtraBold.ttf',26),anchor='rm',fill=(255,255,255,215),stroke_width=2,stroke_fill=(0,0,0,170))
    return im
def tagl(t,c=YEL,x=90,y=880,s=84):
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); f=F(AN,s); b=d.textbbox((x+30,y),t,font=f,anchor='lm')
    d.rectangle([x-14,b[1]-20,x,b[3]+20],fill=RED+(255,)); d.rectangle([x,b[1]-20,b[2]+30,b[3]+20],fill=c+(255,)); d.text((x+30,y),t,font=f,anchor='lm',fill=BLK if c in(YEL,WHT) else WHT); return im
def quote():
    im=Image.new('RGBA',(W,H)); d=ImageDraw.Draw(im); f=F('Mukta-ExtraBold.ttf',74)
    d.rectangle([210,300,224,760],fill=RED+(255,)); d.rectangle([224,300,1710,760],fill=BLK+(205,))
    for i,l in enumerate(["“डॉक्टर कहता है, ये उसी धूल की वजह से है","जो मैं रोज़ सांस में लेती हूं।”"]): d.text((275,410+i*110),l,font=f,anchor='lm',fill=WHT)
    d.text((275,670),"— MAHILA MAZDOOR, PANIPAT",font=F(AN,48),anchor='lm',fill=YEL)
    d.text((1690,785),"Source: Club of Mozambique, Oct 2025",font=F('Mukta-ExtraBold.ttf',26),anchor='rm',fill=(255,255,255,215)); return im
CM="Club of Mozambique, Oct 2025"; TR="The Tribune, Jul 2025"
# start,end,animation,image
O=[(A(0),A(2.5),'s',slam("PANIPAT",size=360)),(A(4.4),A(6.85),'s',slam("3 BATTLES",size=300)),
(A(7),A(10.85),'s',slam("1526",'BABAR  VS  IBRAHIM LODI',340)),(A(10.95),A(14.1),'s',slam("1556",'AKBAR  VS  HEMU',340)),(A(14.2),A(17.65),'s',slam("1761",'MARATHA  VS  ABDALI',340)),
(A(18.6),A(20.7),'f',slam("THE END?",size=190)),(A(22.6),A(24.9),'s',slam("4TH BATTLE",'JO KITAABON MEIN NAHI HAI',300,box=RED)),(A(26.3),A(29),'f',tagl("AAJ. ISI WAQT.")),
(A(29.6),A(31.6),'f',slam("NA TALWAR.  NA TOPKHANA.",size=170)),(A(32.4),A(34.0),'f',tagl("DUSHMAN: SAMANDAR PAAR SE")),(A(35.7),A(36.95),'s',slam("HAZAARON TON",size=250)),
(A(38.6),A(40.7),'s',slam("AAPKE PURANE KAPDE!",size=230,box=RED)),(A(46),A(48.15),'s',slam("PANIPAT KYUN MANGWATA HAI?",size=170)),(A(49.4),A(50.95),'s',slam("JEET KISKI?",size=260,color=YEL)),
(A(51.1),B(-.15),'s',slam("PANIPAT KI CHAUTHI LADAI",'DUNIYA KE KACHRE KE KHILAAF',190,box=RED,cy=480)),
(B(.6),B(3.3),'f',tagl("HAZAARON KM DOOR...")),(B(6.9),B(8.7),'f',tagl("2-4 BAAR PEHNA...")),(B(9.2),B(13.9),'f',tagl("PHIR: DAAN KA DIBBA"))]
for t,c in [(14.35,'GERMANY'),(15.15,'SPAIN'),(15.8,'ITALY'),(16.5,'FRANCE'),(17.3,'CANADA'),(18.3,'AMERICA')]: O.append((B(t),B({14.35:15.1,15.15:15.75,15.8:16.45,16.5:17.25,17.3:18.25,18.3:20}[t]),'s',slam(c,size=250)))
O+=[(B(23),B(26.2),'f',tagl("GUJARAT KE BANDARGAAH")),(B(29.5),B(30.75),'s',slam("PANIPAT",size=330,box=RED)),(B(31.4),B(33.7),'f',tagl("KABHI: SENAAYEIN")),(B(34.1),B(36.8),'f',tagl("AAJ: KAPDON KE PAHAAD",RED)),
(B(38.4),B(43.6),'f',fact("PANIPAT",[[("~10 LAKH TON",1),("KAPDE KA KACHRA",0)],[("HAR SAAL",1),("RECYCLE",0)]],CM)),(B(45.6),B(48.7),'s',slam("CASTOFF CAPITAL",'UTRE HUE KAPDON KI RAAJDHAANI',240)),
(B(50.9),B(52.5),'f',tagl("STEP 1: CHHANTAI")),(B(52.6),B(53.45),'s',slam("LAAL",size=330,color=(255,70,70))),(B(53.5),B(54.35),'s',slam("NEELA",size=330,color=(90,160,255))),(B(54.4),B(55.5),'s',slam("SAFED",size=330)),
(B(56),B(58.4),'f',tagl("PEHNNE LAYAK = BAZAAR")),(B(58.8),B(61.6),'f',tagl("STEP 2: MACHINE KA MUNH")),(B(65),B(67.2),'s',slam("SAB BAN GAYA RUI!",size=220)),(B(67.5),B(69.3),'f',tagl("STEP 3: KATAAI")),(B(69.6),B(71.5),'s',slam("NAYA DHAAGA",size=260,color=YEL)),
(B(76.6),B(79.8),'f',tagl("KAI MILLS: DOBARA RANGNA NAHI")),(B(80.2),B(82.6),'f',fact("KAI MILLS MEIN",[[("NO",1),("NAYA RANG",0)],[("NO",1),("RANGAAI KA PAANI",0)]],TR)),(B(82.9),B(85.1),'s',slam("PANIPAT KA SECRET",size=230,box=RED)),
(B(86.3),B(87.5),'s',slam("KAMBAL • DARI",size=230)),(B(87.6),B(90),'s',slam("BATHMAT • PARDE",size=230)),(B(90.9),B(93.6),'f',tagl("BACHI HUI DHOOL?")),(B(94.2),B(96.8),'f',tagl("GADDE + SOFE KI BHARAAI")),
(B(100.4),B(108.6),'f',fact("PANIPAT KA SIZE",[[("~20,000",1),("CHHOTI-BADI UNITS",0)],[("3 LAKH+",1),("LOGON KI ROZI",0)]],CM)),(B(110.4),B(114.8),'f',fact("HAR ROZ",[[("~30 LAKH KILO",1),("RECYCLED DHAAGA",0)]],TR)),(B(115.6),B(118.6),'f',tagl("BADA HISSA = EXPORT")),
(B(120.2),B(123),'f',tagl("KACHRA SAMAJHKAR PHENKI SHIRT")),(B(125.7),B(128),'s',slam("WAPAS USI KE GHAR?!",size=220)),(B(131.9),B(133.9),'f',tagl("KACHRA KHATAM + KAMAAI SHURU")),
(B(134.4),B(137.2),'s',slam("LEKIN...",size=320,color=(255,60,60))),(B(138.2),B(140.8),'s',slam("KEEMAT: MAZDOOR",size=220,box=RED)),(B(141.6),B(144.7),'f',tagl("HAWA MEIN MAHEEN RESHE",WHT)),(B(145.2),B(147.7),'f',tagl("SEEDHA PHEPHDON TAK",RED)),
(B(149.9),B(155.4),'f',quote()),(B(155.9),B(158),'s',slam("MASK? KAI JAGAH NAHI",size=190)),(B(159),B(163.4),'f',fact("AAROP",[[("GANDA PAANI",1),("SEEDHE NAALON MEIN",0)]],CM)),(B(164.2),B(167),'f',tagl("NAALE = YAMUNA TAK",RED)),
(B(168),B(171.7),'f',tagl("UNIT MAALIK: AAROP GALAT",WHT)),(B(172.5),B(177.1),'f',fact("NGT KI JAANCH",[[("32",0),("MEIN SE",0),("31 UNIT AVAIDH",1)]],CM)),
(B(177.6),B(180.45),'s',slam("DUNIYA KA KOODEDAAN?",size=210)),(B(180.5),B(181.45),'s',slam("NAHI!",size=420,box=RED)),(B(184.4),B(187),'s',slam("DOBARA SHURU",size=260,color=YEL)),
(B(188.3),B(189.75),'f',tagl("SAAF HAWA")),(B(189.95),B(191.2),'f',tagl("SAAF PAANI")),(B(191.4),B(193.3),'f',tagl("MAZDOOR KI SURAKSHA")),(B(195),B(197),'s',slam("JEET SABKI",size=260,box=RED,cy=830)),
(B(202),B(204.8),'f',tagl("AGLA PATA: PANIPAT?")),(B(205.3),B(209.2),'f',fact("COMMENT KARO",[[("AAPKE GHAR MEIN",0),("PANIPAT KA KAMBAL",1),("HAI?",0)]])),
(B(209.7),END,'s',slam("LIKE • SHARE • SUBSCRIBE",'AGLI KAHAANI JALD',190,box=RED,cy=480))]
O=[(s,e,a)+crop(im) for s,e,a,im in O]
def blend(fr,im,x,y,al):
    a=np.asarray(im); h,w=a.shape[:2]; x0,y0=max(x,0),max(y,0); x1,y1=min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0: return
    a=a[y0-y:y1-y,x0-x:x1-x]; m=a[...,3:].astype(np.uint16)
    m=(m*int(al*256))>>8; r=fr[y0:y1,x0:x1]
    r[:]=((r*(255-m)+a[...,:3].astype(np.uint16)*m)//255).astype(np.uint8)
def draw(fr,t):
    for s,e,k,im,b in O:
        if not s<=t<e: continue
        u=t-s; out=min(1,(e-t)/.13)
        if k=='s':
            p=min(1,u/.2); sc=1+.55*(1-p)**3+.012*u; w,h=int(im.width*sc),int(im.height*sc)
            j=im.resize((w,h),Image.BILINEAR); cx,cy=(b[0]+b[2])//2,(b[1]+b[3])//2
            q=int(14*max(0,1-u/.35)*np.sin(u*70)); blend(fr,j,cx-w//2+q,cy-h//2,min(1,p*1.5)*out)
        else:
            p=min(1,u/.28); blend(fr,im,b[0]-int(110*(1-p)**3),b[1],p*out)
def cuts():
    f=[round(s[0]*FPS) for s in S]+[round(END*FPS)]
    return [(i,f[i],f[i+1]) for i in range(len(S))]
def src(i,n):
    s=S[i]; z=s[4] if len(s)>4 else (1,.5,.5); w,h=int(W*z[0])//2*2,int(H*z[0])//2*2; dur=n/FPS
    vf=f"fps={FPS},scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop={W}:{H}:(iw-{W})*{z[1]}:(ih-{H})*{z[2]},"
    vf+=f"scale=w='trunc({W}*(1+0.045*t/{max(dur,2)})/2)*2':h=-2:eval=frame:flags=bicubic,crop={W}:{H},setsar=1,{G_[s[3]]},tpad=stop=-1:stop_mode=clone,format=rgb24"
    return ["ffmpeg","-v","error","-threads","1","-ss",str(s[2]),"-i",f"{D}/clips/{s[1]}.mp4","-an","-vf",vf,"-frames:v",str(n),"-f","rawvideo","-"]
def seg(c):
    i,a,z=c; n=z-a; o=f"{OUT}/{i:03d}.mp4"
    r=subprocess.Popen(src(i,n),stdout=subprocess.PIPE)
    e=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-vf","scale=out_color_matrix=bt709:out_range=tv,format=yuv420p","-c:v","libx264","-preset","veryfast","-crf","16","-threads","2","-g","60","-colorspace","bt709","-color_primaries","bt709","-color_trc","bt709","-video_track_timescale","30000",o],stdin=subprocess.PIPE)
    for k in range(n):
        q=r.stdout.read(W*H*3)
        if len(q)<W*H*3: raise SystemExit(f"short read shot {i} {S[i]} frame {k}/{n}")
        fr=np.frombuffer(q,np.uint8).reshape(H,W,3).copy(); t=(a+k)/FPS
        if k<2 and any(abs(s-a/FPS)<.06 and an=='s' for s,_,an,*_ in O): fr=(fr*.45+255*.55).astype(np.uint8)
        draw(fr,t)
        if t>END-.7: fr=(fr*max(0,(END-t)/.7)).astype(np.uint8)
        e.stdin.write(fr.tobytes())
    e.stdin.close(); r.wait(); 
    if e.wait(): raise SystemExit("encode failed")
    return i
def still(t):
    i,a,z=[c for c in cuts() if c[1]<=t*FPS<c[2]][0]; k=int(t*FPS)-a
    q=subprocess.run(src(i,k+1),capture_output=True).stdout[-W*H*3:]
    fr=np.frombuffer(q,np.uint8).reshape(H,W,3).copy(); draw(fr,t); return Image.fromarray(fr).resize((480,270))
if __name__=='__main__':
    json.dump([(s,k) for s,_,k,*_ in O],open(D+"/sfx.json","w")); json.dump([s[0] for s in S],open(D+"/cuts.json","w"))
    if len(sys.argv)>2:
        ts=[(o[0]+min(o[1]-.2,o[0]+.7))/2+.25 for o in O]; P=Pool(4).map(still,ts,chunksize=1); c=6; g=Image.new('RGB',(480*c,270*-(-len(P)//c)))
        for i,p in enumerate(P): g.paste(p,(480*(i%c),270*(i//c)))
        g.save(D+"/stills.jpg",quality=85); print(len(P))
    else:
        for i in Pool(4).imap_unordered(seg,sorted(cuts(),key=lambda c:c[1]-c[2]),chunksize=1): print(i,end=' ',flush=True)
