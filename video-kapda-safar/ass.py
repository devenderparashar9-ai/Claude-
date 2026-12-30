import json,re,story
P=json.load(open('plan.json'))
def tc(t,s='.'):
    if s==',': ms=round(t*1000); return '%02d:%02d:%02d,%03d'%(ms//3600000,ms//60000%60,ms//1000%60,ms%1000)
    c=round(t*100); return '%d:%02d:%02d.%02d'%(c//360000,c//6000%60,c//100%60,c%100)
H='''[Script Info]
ScriptType: v4.00+
PlayResX: 1920
PlayResY: 1080
WrapStyle: 2
ScaledBorderAndShadow: yes
YCbCr Matrix: TV.709

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Cap,Mukta SemiBold,79,&H00FFFFFF,&H0,&H00121315,&H90000000,0,0,0,0,100,100,0,0,1,5.5,3,2,160,160,36,1
Style: Big,Mukta ExtraBold,215,&H00FFFFFF,&H0,&H00121315,&H90000000,0,0,0,0,100,100,0,0,1,6,5,1,130,130,330,1
Style: Small,Mukta SemiBold,82,&H005AB2DC,&H0,&H00121315,&H90000000,0,0,0,0,100,100,0,0,1,5,3,1,134,130,290,1
Style: Num,Mukta ExtraBold,330,&H003A46E8,&H0,&H00101013,&H90000000,0,0,0,0,100,100,0,0,1,4,4,5,60,60,60,1
Style: Chap,Mukta ExtraBold,215,&H00FFFFFF,&H0,&H00101013,&H90000000,0,0,0,0,100,100,0,0,1,4,4,5,60,60,60,1
Style: T1,Mukta SemiBold,165,&H00FFFFFF,&H0,&H00101013,&H90000000,0,0,0,0,100,100,0,0,1,4,5,5,60,60,60,1
Style: T2,Mukta ExtraBold,380,&H003CB4FF,&H0,&H00101013,&H90000000,0,0,0,0,100,100,0,0,1,6,7,5,60,60,60,1
Style: Lab,Mukta ExtraBold,80,&H00FFFFFF,&H0,&H00101013,&H90000000,0,0,0,0,100,100,0,0,1,4,2,4,0,0,0,1
Style: Tag,Mukta Medium,33,&H00E6E6E6,&H0,&H64121315,&H64121315,0,0,0,0,100,100,0,0,3,7,0,9,50,44,38,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
'''
def lines(w):
    s=' '.join(w); w=s.split()
    if len(s)<=36: return [w]
    best=min(range(1,len(w)),key=lambda k:abs(len(' '.join(w[:k]))-len(' '.join(w[k:])))+(0 if w[k-1][-1] in '।,?:' else 3)+(8 if w[k].strip('।,?') in('लाख','करोड़','दिन','पीस','रुपये','है','हैं','है।','हैं।','का','की','के','को','से','में','पर','ने','×','=','+','–') else 0)); return [w[:best],w[best:]]
key=lambda w:bool(re.search(r'\d',w)) and 'B2B' not in w
ev=[];srt=[]
for n,c in enumerate(P['caps'],1):
    L=lines(c['w']); srt.append(f"{n}\n{tc(c['a'],',')} --> {tc(c['b'],',')}\n"+'\n'.join(' '.join(l) for l in L)+'\n')
    def f(l):
        o=[];
        for i,w in enumerate(l):
            hot=key(w) or (w.strip('।,?')in('करोड़','लाख','×','=') and i and (key(l[i-1]) or l[i-1] in '×='))
            o.append('{\\c&H5AB2DC&}'+w+'{\\c&HFFFFFF&}' if hot else w)
        return ' '.join(o)
    ev.append(f"Dialogue: 1,{tc(c['a'])},{tc(c['b'])},Cap,,0,0,0,,{{\\fad(60,60)}}"+'\\N'.join(f(l) for l in L))
G=[s for s in P['shots'] if s['v'][0]=='k']
for o in P['ov']:
    b=min([o['b']]+[g['at'] for g in G if g['at']>o['a']])
    ev.append(f"Dialogue: 2,{tc(o['a'])},{tc(b)},Big,,0,0,0,,{{\\an1\\pos(130,778)\\fad(220,180)}}{o['big']}")
    if o['small']: ev.append(f"Dialogue: 3,{tc(o['a']+.12)},{tc(b)},Small,,0,0,0,,{{\\an1\\pos(136,852)\\fad(220,180)}}{o['small']}")
for s in G:   # cards: words over real footage
    a,b=s['at'],s['end']; n,t=s['v'][3],s['v'][4]; e=lambda st,x,y,txt,d,extra='':ev.append(f"Dialogue: 4,{tc(a+d)},{tc(b-.08)},{st},,0,0,0,,{{\\an5\\pos({x},{y})\\fad(260,200)\\fscx92\\fscy92\\t(0,900,0.5,\\fscx100\\fscy100){extra}}}{txt}")
    if s['seg']=='title': e('T1',960,270,'उतरी हुई शर्ट का',.25); e('T2',960,540,'आखिरी सफ़र',.6)
    elif s['seg']=='end': e('T1',960,255,'इसकी असली कीमत',.2); e('T2',960,530,'कौन चुकाएगा?',.6); e('T1',960,800,'कमेंट में लिखिए',1.5,'\\fs120\\c&H3CB4FF&')
    else: e('Num',960,360,n,.1); e('Chap',960,590,t,.3)
import os   # place names that follow the 3D globe
for s in P['shots']:
    f='b3d/out/%s.json'%s['v'][1][2:]
    if not s['v'][1].startswith('b_globe') or not os.path.exists(f): continue
    J=json.load(open(f)); N=round(s['dur']*25); o0=round(s['v'][2]*25)+1; mx=max(map(int,J)); sl=max(1,N/(mx-o0)); names=[x[0] for x in J['1']]
    for z,nm in enumerate(names):
        vis=0
        for k in range(N):
            x=J[str(min(mx,int(o0+k/sl)))][z]; vis=min(1,vis+.12) if x[3] else max(0,vis-.2)
            if vis<=0 or not(.02<x[1]<.9 and .05<x[2]<.96): continue
            dy=-34 if nm in('कनाडा','जापान') else 30 if nm=='कोरिया' else 0; big='\\fs124\\c&H3CB4FF&' if nm=='पानीपत' else ''
            ev.append(f"Dialogue: 5,{tc(s['at']+k/25)},{tc(s['at']+(k+1)/25)},Lab,,0,0,0,,{{\\an4\\pos({x[1]*1920+(74 if nm=='पानीपत' else 40):.1f},{(1-x[2])*1080+dy:.1f})\\alpha&H{int(255*(1-vis)):02X}&{big}}}{nm}")
run=None;runs=[]
for s in P['shots']:
    x=story.TAG.get(s['seg']) if s['v'][0]=='c' else None
    if run and run[2]==x and abs(run[1]-s['at'])<.01: run[1]=s['end']
    elif x: run=[s['at'],s['end'],x]; runs.append(run)
    else: run=None
for a,b,x in runs: ev.append(f"Dialogue: 0,{tc(a)},{tc(b)},Tag,,0,0,0,,{x}")
open('cap.ass','w').write(H+'\n'.join(ev)+'\n'); open('cap.srt','w').write('\n'.join(srt)); print(len(srt),'captions',len(runs),'tag runs')
