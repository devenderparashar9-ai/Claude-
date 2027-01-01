import json,subprocess as sp,os,sys,re,numpy as np
from concurrent.futures import ThreadPoolExecutor as T
from PIL import Image
TL=json.load(open('work/tl.json'));W=TL['words'];SEG=TL['seg'];TOT=round(TL['total']*30)/30
n=lambda s:re.sub(r'[^\u0900-\u097F]','',s).replace('़','')
def at(i,w=None,k=0):
    if w is None: return 0 if i==0 else SEG[i][0]-.35
    h=[t for a,t,g in W if g==i and n(a)==n(w)]
    return h[k]-.12
C=dict(notes='px4112664',cnt='px15534764',mach='px31593748',mkt1='px28302683',mkt2='px30802352',mkt3='px35315372',auto1='px30798273',auto2='px14366030',tea1='px32355849',tea2='px39913311',old='px5327895',fam='px7789496',farm='px26712493',goat='px13453587',dig='px4684285',drop='mk44771')
e0=SEG[0][1]
# start, clip, in, zoom, cx, cy   (notes clip: never before 7s, a withdrawn Rs 2000 note is visible there)
SH=[(0,'notes',12.2,1,.5,.5),(at(0,'तो'),'cnt',0,1,.5,.5),(at(0,'क्या',1),'mkt1',0,1,.5,.5),(e0+.2,'auto1',0,1,.5,.5),
(at(1),'tea1',0,1,.5,.5),(at(1,'सबसे'),'notes',7.6,1,.5,.5),(at(1,'दस'),'mach',1.2,1,.5,.5),(at(1,'न'),'mkt2',0,1,.5,.5),
(at(2),'mkt3',0,1,.5,.5),(at(2,'असल'),'auto1',8,1,.5,.5),(at(2,'नोट',1),'farm',1,1,.5,.5),
(at(3),'notes',7.2,1,.5,.5),(at(3,'पहला'),'notes',12.9,1.3,1,.75),
(at(4),'UV',0,1,0,0),
(at(5),'notes',8.5,1.3,0,.8),(at(5,'सोचिए'),'mkt1',3,1,.5,.5),(at(5,'सब्ज़ी'),'mkt2',4,1,.5,.5),(at(5,'चाय'),'tea2',0,1,.5,.5),(at(5,'ऑटो'),'auto2',0,1,.5,.5),(at(5,'बेचारा'),'notes',9.6,1.3,0,1),
(at(6),'mach',2.5,1,.5,.5),(at(6,'जैसे'),'notes',13.8,1.3,1,.7),(at(6,'इससे'),'drop',2,1,.5,.5),
(at(7),'auto1',14,1,.5,.5),(at(7,'इस'),'mach',5,1.15,.5,1),(at(7,'क्या',1),'notes',10.3,1,.5,.5),(at(7,'प्लास्टिक',1),'mkt3',1,1,.5,.5),(at(7,'ये'),'cnt',0.5,1,.5,.5),
(at(8),'notes',13.2,1,.5,.5),(at(8,'अब'),'auto1',4,1,.5,.5),(at(8,'नक़ली'),'mach',4.5,1,.5,.5),(at(8,'और',2),'tea1',6,1,.5,.5),
(at(9),'old',2,1.18,0,.35),(at(9,'सही'),'farm',8,1,.5,.5),
(at(10),'fam',0,1,.5,.5),(at(10,'और'),'notes',7.3,1,.5,.5),(SEG[-1][1]+.1,'mkt3',1,1,.5,.5)]
st=[round(s[0]*30) for s in SH]+[round(TOT*30)]
CD=[('hook1',.25,at(0,'तो')),('hook2',at(0,'तो')+.3,at(0,'क्या',1)),('hook3',at(0,'क्या',1)+.15,e0+.15),('title',e0+.25,at(1)-.05),
('calm',at(1)+.5,at(1,'सबसे')-.1),('old',at(1,'आपके'),at(1,'न')-.1),('old2',at(1,'न')+.1,SEG[1][1]+.2),
('myth',at(2,'कई'),at(2,'असल')-.1),('fact',at(2,'असल')+.3,SEG[2][1]+.2),
('three',at(3,'दस'),at(3,'पहला')-.1),('wm',at(3,'पहला')+.2,SEG[3][1]+.2),
('paper',at(5)+.5,at(5,'सोचिए')-.1),('hundred',at(6,'इस'),at(6,'जैसे')+1),('hundred2',at(6,'इससे')+.2,SEG[6][1]+.25),
('chip',at(7,'क्या'),at(7,'क्या',1)-.1),('poly',at(7,'क्या',1)+.1,SEG[7][1]+.2),
('design',at(8)+.5,at(8,'अब')-.1),('why',at(8,'दो'),SEG[8][1]+.25),
('scam',at(9,'बदलवाने')-.4,at(9,'सही')-.1),('site',at(9,'सही')+.2,SEG[9][1]+.25),
('share',at(10)+.5,at(10,'और')-.1),('ask',at(10,'कमेंट'),SEG[10][1]+.0),('end',SEG[10][1]+.2,TOT+1)]
if __name__=='__main__':
    for a,b in zip(st,st[1:]): assert b-a>=12,(a,b)
    print('max shot',max(b-a for a,b in zip(st,st[1:]))/30,'total',TOT)
    os.makedirs('shots',exist_ok=True)
    def dur(f): return float(sp.check_output(['ffprobe','-v','error','-select_streams','v','-show_entries','stream=duration','-of','csv=p=0',f]).split()[0])
    def shot(k):
        if os.environ.get('KEEP') and str(k) not in os.environ.get('REDO','').split(','): return
        _,c,i,z,cx,cy=SH[k]; N=st[k+1]-st[k]; need=N/30+.05; o=f'shots/{k:02d}.mp4'
        enc=['-frames:v',str(N),'-an','-c:v','libx264','-preset','veryfast','-crf','13','-pix_fmt','yuv420p','-colorspace','bt709','-video_track_timescale','30000',o]
        if c=='UV': cmd=['-framerate','30','-i','gfx/uv/%04d.jpg','-vf',f'tpad=stop_mode=clone:stop_duration=9,scale=1920:1080:out_color_matrix=bt709,format=yuv420p']+enc
        else:
            f=f'src/{C[c]}.mp4'; av=dur(f)-i; sl=max(1,need/av); 
            if sl>1.55: print('SLOW',k,c,round(sl,2))
            w,h=int(1920*z)//2*2,int(1080*z)//2*2
            col={'notes':'eq=gamma=1.28:contrast=1.08:saturation=1.18','tea2':'eq=gamma=1.25:saturation=1.1','mkt3':'eq=gamma=1.12:saturation=1.08','farm':'eq=saturation=.85'}.get(c,'eq=contrast=1.03:saturation=1.05')
            cmd=['-ss',str(i),'-i',f,'-vf',f'setpts={sl}*(PTS-STARTPTS),fps=30,scale={w}:{h}:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080:(iw-1920)*{cx}:(ih-1080)*{cy},{col},unsharp=5:5:0.45,tpad=stop_mode=clone:stop_duration=2,setsar=1,format=yuv420p']+enc
        sp.run(['ffmpeg','-v','error','-y','-threads','2']+cmd,check=True)
    with T(3) as ex: list(ex.map(shot,range(len(SH))))
    open('shots/l.txt','w').write(''.join(f"file '{k:02d}.mp4'\n" for k in range(len(SH))))
    # captions
    f=lambda t:f'{int(t//3600)}:{int(t//60)%60:02d}:{t%60:05.2f}'; g=lambda t:f'{int(t//3600):02d}:{int(t//60)%60:02d}:{int(t%60):02d},{int(t%1*1000):03d}'
    L=[];cur=[]
    for j,(a,t,i) in enumerate(W):
        cur.append((a,t)); nx=W[j+1] if j+1<len(W) else None
        if nx is None or nx[2]!=i or a[-1] in '।?!' or (a[-1]==',' and len(cur)>=3) or len(' '.join(x for x,_ in cur))> 24:
            en=(nx[1]-.05 if nx and nx[2]==i else SEG[i][1]+.15); en=min(en,cur[-1][1]+1.3)
            L.append((cur[0][1]-.05,en,' '.join(x for x,_ in cur))); cur=[]
    open('work/cap.ass','w').write('[Script Info]\nPlayResX: 1920\nPlayResY: 1080\n[V4+ Styles]\nFormat: Name,Fontname,Fontsize,PrimaryColour,OutlineColour,BackColour,Bold,BorderStyle,Outline,Shadow,Alignment,MarginL,MarginR,MarginV\nStyle: D,Mukta ExtraBold,124,&H00FFFFFF,&H00101418,&H80000000,0,1,8,2,2,80,80,48\n[Events]\nFormat: Start,End,Style,Text\n'+''.join(f'Dialogue: {f(a)},{f(b)},D,{t.rstrip("।,")}\n' for a,b,t in L))
    open('work/cap.srt','w').write('\n'.join(f'{k+1}\n{g(a)} --> {g(b)}\n{t}\n' for k,(a,b,t) in enumerate(L)))
    # audio: music only where nobody speaks (title + end), soft whoosh on cards
    vs,ve=e0+.1,SEG[1][0]; es=SEG[-1][1]+.05
    wh=[a for c,a,b in CD if c not in('hook1',)]
    fc=['[0]highpass=f=65,equalizer=f=180:t=q:w=1:g=1,equalizer=f=3000:t=q:w=1:g=1.2,acompressor=threshold=-22dB:ratio=2:attack=15:release=200:knee=6,deesser=i=0.2[v]',
     f'[1]asplit[m1][m2];[m1]atrim=0:{ve-vs+.25},afade=t=in:d=0.25,afade=t=out:st={ve-vs-.55}:d=0.8,volume=0.5,adelay={int(vs*1000)}:all=1[a1]',
     f'[m2]atrim=8:{8+TOT-es},asetpts=PTS-STARTPTS,afade=t=in:d=0.5,afade=t=out:st={TOT-es-1.6}:d=1.6,volume=0.5,adelay={int(es*1000)}:all=1[a2]',
     f'[2]volume=0.20,asplit={len(wh)}'+''.join(f'[w{k}]' for k in range(len(wh)))]+[f'[w{k}]adelay={int(max(0,t-.12)*1000)}:all=1[x{k}]' for k,t in enumerate(wh)]
    fc.append('[v]aformat=channel_layouts=stereo[vv];[vv][a1][a2]'+''.join(f'[x{k}]' for k in range(len(wh)))+f'amix=inputs={3+len(wh)}:normalize=0:duration=longest,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[o]')
    sp.run(['ffmpeg','-v','error','-y','-i','audio/voice_raw.wav','-i','audio/m169.mp3','-i','audio/s1485.mp3','-filter_complex',';'.join(fc),'-map','[o]','-t',str(TOT),'audio/mix.wav'],check=True)
    # final
    inp=['-f','concat','-safe','0','-i','shots/l.txt']; fl=[]; last='0:v'
    for k,(c,a,b) in enumerate(CD):
        im=Image.open(f'gfx/c_{c}.png'); bb=im.getbbox(); im.crop(bb).save(f'gfx/x_{c}.png'); b=min(b,TOT); full=c in('title','end')
        inp+=['-loop','1','-framerate','30','-t',f'{b-a:.3f}','-i',f'gfx/x_{c}.png']
        fl.append(f'[{k+1}:v]format=yuva420p,fade=t=in:d=0.25:alpha=1'+('' if c=='end' else f',fade=t=out:st={b-a-.2:.3f}:d=0.2:alpha=1')+f',setpts=PTS+{a:.3f}/TB[p{k}]')
        y=str(bb[1]) if full else f"{bb[1]}-36*pow(max(0\\,1-(t-{a:.3f})/.3)\\,2)"
        fl.append(f"[{last}][p{k}]overlay=x={bb[0]}:y={y}:eof_action=pass:enable='between(t,{a:.3f},{b:.3f})'[q{k}]"); last=f'q{k}'
    fl.append(f'[{last}]ass=work/cap.ass:fontsdir=fonts,fade=t=out:st={TOT-.5}:d=0.5,format=yuv420p[out]')
    sp.run(['ffmpeg','-v','error','-y']+inp+['-i','audio/mix.wav','-filter_complex',';'.join(fl),'-map','[out]','-map',f'{len(CD)+1}:a','-t',str(TOT),'-r','30','-c:v','libx264','-preset','veryfast','-crf','17','-profile:v','high','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','256k','-movflags','+faststart','out.mp4'],check=True)
    print('done',os.path.getsize('out.mp4')/1e6)
