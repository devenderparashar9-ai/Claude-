# builds the timeline: voice placement, shots, captions, overlays -> plan.json
import json,os,glob,subprocess,story
from parse2 import segs
FPS=25; S=segs(); A={}; 
for s in S:
    f=f"pa/{s['i']:03d}.json"
    A[s['i']]=json.load(open(f)) if os.path.exists(f) else dict(dur=len(s['say'].split())/3.05,tok=None,est=1)
    a=A[s['i']]
    if not a.get('tok'):
        n=len(s['toks']); a['tok']=[[a['dur']*k/n,a['dur']*(k+1)/n] for k in range(n)]
gap={1:.5,3:.6,4:1.2,5:.7,11:.7,13:.7,16:.7,19:.7,20:1.0,22:.7,24:.8,26:.9,27:.8,28:.7,31:.8,32:.9,33:.6,34:.8,35:1.4,37:.8,39:.9,40:.8,41:.9,45:.7,48:.6,49:.8,50:.8,51:.9,53:.8,54:.9,55:1.0,56:.9}; gap={k:round(v*.72,2) for k,v in gap.items()}
t=.9; st={}; ch='INTRO'; marks={}
fr=lambda x:round(x*FPS)/FPS
for s in S:
    i=s['i']
    if s['ch']!=ch:
        n=s['ch']
        if ch=='INTRO': marks['title']=fr(t+.2); t=marks["title"]+4.2
        if n.startswith('CH'): marks['chap'+n[2:]]=fr(t+(.0 if ch=='INTRO' else .25)); t=marks['chap'+n[2:]]+2.6
        else: t+=1.0
        ch=n
    st[i]=round(t,4); t+=A[i]['dur']+gap.get(i,.36)
end=fr(t+.15); total=end+5.5; marks['end']=end
D={s['i']:s for s in S}
def cue(i,c,frac=None):
    if c is None: return st[i]
    d=D[i]; 
    if frac: 
        k=[z for z,x in enumerate(d['toks']) if x[0].startswith(c.split()[0])][0]; a,b=A[i]['tok'][k]; return st[i]+a+(b-a)*float(frac)
    pos=d['disp'].index(c); p=0
    for k,x in enumerate(d['toks']):
        if p+len(x[0])>pos: return st[i]+A[i]['tok'][k][0]
        p+=len(x[0])+1
shots=[]
for a,b,v in story.V:
    if a=='title': at=marks['title']
    elif a=='chap': at=marks['chap%d'%b]
    elif a=='end': at=marks['end']
    else: at=cue(a,b)-(.22 if b is None else .12)
    shots.append(dict(at=0 if not shots else fr(at),seg=a,v=v))
for k,s in enumerate(shots): s['end']=shots[k+1]['at'] if k+1<len(shots) else fr(total); s['dur']=round(s['end']-s['at'],3)
LEN=dict(hero=5.3,khuli=5.16,khuli_r=5.16,taar_tight=4.36,taar_loose=4.44,grade=6.8,press_loose=2.9,press_tight=3.2,godown=5.3)
for s in shots:
    if s['v'][1] in LEN: s['v']=('c',s['v'][1],round(max(0,min(s['v'][2],LEN[s['v'][1]]-s['dur']-.12)),2))
for s in shots:
    if s['v'][0]=='g': s['P']={k:(round(cue(*c)-s['at'],3) if isinstance(c,tuple) else c) for k,c in s['v'][2].items()}
# captions
caps=[]
POST=('है','हैं','का','की','के','को','से','में','पर','ने','तक','भी','ही','तो','था','थी','थे','रुपये','करोड़','लाख','दिन','पीस','बार','सकता','सकती','पड़ेगी','पड़ता','जाता','जाती','जाते','होती','होता','रहा','रही')
def pieces(w):
    L=lambda a,b:len(' '.join(w[a:b])); n=len(w)
    if L(0,n)<=66: return [(0,n)]
    import math; m=math.ceil(L(0,n)/60); best={0:(0,[])}
    for step in range(m):
        nb={}
        for a0,(c0,pp) in best.items():
            for b0 in range(a0+1,n+1):
                l=L(a0,b0)
                if l>68: break
                c=c0+(l-L(0,n)/m)**2
                if b0<n:
                    x=w[b0].strip('।,?:;'); 
                    if x in POST: c+=500
                    if w[b0-1][-1]==',': c-=260
                    if any(z.isdigit() for z in w[b0-1]): c+=300
                if b0 not in nb or c<nb[b0][0]: nb[b0]=(c,pp+[(a0,b0)])
        best=nb
    return best[n][1] if n in best else [(0,n)]
for s in S:
    i=s['i']; w=[x[0] for x in s['toks']]; st0=0; sent=[]
    for k,x in enumerate(w):
        if x[-1] in '।?:' : sent.append((st0,k+1)); st0=k+1
    if st0<len(w): sent.append((st0,len(w)))
    # join very short neighbouring sentences
    k=0
    while k<len(sent)-1:
        a0,b0=sent[k];a1,b1=sent[k+1]
        if len(' '.join(w[a0:b1]))<=64 and (min(len(' '.join(w[a0:b0])),len(' '.join(w[a1:b1])))<=16): sent[k]=(a0,b1); sent.pop(k+1)
        else: k+=1
    for a0,b0 in sent:
        for p,q in pieces(w[a0:b0]): caps.append(dict(a=st[i]+A[i]['tok'][a0+p][0],b=st[i]+A[i]['tok'][a0+q-1][1],seg=i,w=w[a0+p:a0+q]))
for k,c in enumerate(caps):
    nx=caps[k+1]['a'] if k+1<len(caps) else 1e9
    c['a']=max(0,c['a']-.04); c['b']=min(max(c['b']+.25,c['a']+1.0),nx-.06)
ov=[dict(a=cue(i,c)-.1,b=cue(i,c)-.1+d,big=x,small=y) for i,c,d,x,y in story.O]
tl=[[round(st[z['i']],2),round(st[z['i']]+A[z['i']]['dur'],2)] for z in S]
json.dump(dict(tl=tl,total=fr(total),st=st,A=A,marks=marks,shots=shots,caps=caps,ov=ov),open('plan.json','w'),ensure_ascii=False)
if __name__=='__main__':
    print('total',round(total/60,2),'min; shots',len(shots),'caps',len(caps),'est segs',sum('est' in a for a in A.values()))
    for s in shots:
        if (s['v'][0]=='c' and not 1.8<=s['dur']<=7.6) or s['dur']<2: print(s['seg'],s['v'][:2],s['dur'])
    print('capchars',max(len(' '.join(c['w'])) for c in caps),'minlen',min(c['b']-c['a'] for c in caps))
