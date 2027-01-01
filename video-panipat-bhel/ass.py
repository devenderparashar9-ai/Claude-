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
Style: Cap,Mukta SemiBold,90,&H00FFFFFF,&H0,&H00121315,&H90000000,0,0,0,0,100,100,0,0,1,5.5,3,2,160,160,36,1
Style: Big,Mukta ExtraBold,205,&H0045BEFF,&H0,&H00121315,&H90000000,0,0,0,0,100,100,0,0,1,6,5,1,130,130,330,1
Style: Small,Mukta SemiBold,92,&H00FFFFFF,&H0,&H00121315,&H90000000,0,0,0,0,100,100,0,0,1,5,3,1,134,130,290,1
Style: Tag,Mukta ExtraBold,54,&H0045BEFF,&H0,&H28221408,&H28221408,0,0,0,0,100,100,0,0,3,12,0,9,50,60,48,1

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
            o.append('{\\c&H45BEFF&}'+w+'{\\c&HFFFFFF&}' if hot else w)
        return ' '.join(o)
    ev.append(f"Dialogue: 1,{tc(c['a'])},{tc(c['b'])},Cap,,0,0,0,,{{\\fad(60,60)}}"+'\\N'.join(f(l) for l in L))
G=[s for s in P['shots'] if s['v'][0]=='g']
for o in P['ov']:
    b=min([o['b']]+[g['at'] for g in G if g['at']>o['a']]); R=any(x['at']<=o['a']+.2<x['end'] and str(x['v'][1]).startswith('taar') for x in P['shots'])   # finger test: label on the right, clear of the hand
    if o['small']=='उंगली नहीं जाएगी': b=min(b,next(x['end'] for x in P['shots'] if x['at']<=o['a']+.2<x['end'])-.02)
    ev.append(f"Dialogue: 2,{tc(o['a'])},{tc(b)},Big,,0,0,0,,{{{'\\an3\\pos(1790,742)' if R else '\\an1\\pos(130,742)'}\\fad(120,180)\\fscx80\\fscy80\\t(0,260,0.4,\\fscx100\\fscy100)}}{o['big']}")
    if o['small']: ev.append(f"Dialogue: 3,{tc(o['a']+.15)},{tc(b)},Small,,0,0,0,,{{{'\\an3\\pos(1790,815)' if R else '\\an1\\pos(138,815)'}\\fad(220,180)}}{o['small']}")
run=None;runs=[]
for s in P['shots']:
    x=story.TAG.get(s['seg']) if s['v'][0]=='c' else None
    if run and run[2]==x and abs(run[1]-s['at'])<.01: run[1]=s['end']
    elif x: run=[s['at'],s['end'],x]; runs.append(run)
    else: run=None
for a,b,x in runs: ev.append(f"Dialogue: 0,{tc(a)},{tc(b)},Tag,,0,0,0,,{{\\fad(200,150)}}{x}")
open('cap.ass','w').write(H+'\n'.join(ev)+'\n'); open('cap.srt','w').write('\n'.join(srt)); print(len(srt),'captions',len(runs),'tag runs')
