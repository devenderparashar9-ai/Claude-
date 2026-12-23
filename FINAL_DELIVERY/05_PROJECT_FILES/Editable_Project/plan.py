# builds the timeline: voice placement, shots, captions, overlays -> plan.json
import json,os,glob,subprocess,story
from parse2 import segs
FPS=25; S=segs(); A={}; 
for s in S:
    f=f"align/{s['i']:03d}.json"
    A[s['i']]=json.load(open(f)) if os.path.exists(f) else dict(dur=len(s['say'].split())/3.05,tok=None,est=1)
    a=A[s['i']]
    if not a.get('tok'):
        n=len(s['toks']); a['tok']=[[a['dur']*k/n,a['dur']*(k+1)/n] for k in range(n)]
gap={3:.75,4:1.0,14:.6,35:1.7,65:1.1,69:.9,70:1.0}
t=.9; st={}; ch='INTRO'; marks={}
fr=lambda x:round(x*FPS)/FPS
for s in S:
    i=s['i']
    if s['ch']!=ch:
        n=s['ch']
        if ch=='INTRO': marks['title']=fr(t+.2); t=marks['title']+4.0
        if n.startswith('CH'): marks['chap'+n[2:]]=fr(t+(.0 if ch=='INTRO' else .25)); t=marks['chap'+n[2:]]+2.5
        else: t+=1.0
        ch=n
    st[i]=round(t,4); t+=A[i]['dur']+gap.get(i,.5)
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
for s in shots:
    if s['v'][0]=='g': s['P']={k:(round(cue(*c)-s['at'],3) if isinstance(c,tuple) else c) for k,c in s['v'][2].items()}
# captions
caps=[]
for s in S:
    i=s['i']; cur=[]
    def flush():
        if cur: caps.append(dict(a=st[i]+A[i]['tok'][cur[0]][0],b=st[i]+A[i]['tok'][cur[-1]][1],seg=i,w=[s['toks'][k][0] for k in cur])); cur.clear()
    n=len(s['toks'])
    for k in range(n):
        w=s['toks'][k][0]; L=len(' '.join(s['toks'][z][0] for z in cur+[k]))
        if L>66: flush()
        cur.append(k); L=len(' '.join(s['toks'][z][0] for z in cur)); rest=len(' '.join(x[0] for x in s['toks'][k+1:]))
        if w[-1] in '।?' or (w[-1] in ',:' and L>=34 and rest>14) or (L>=44 and rest>=18 and w in('है','हैं','कि','और','से','में','को','तो')): flush()
    flush()
# merge very short captions with the next one in the same segment
k=0
while k<len(caps)-1:
    a,b=caps[k],caps[k+1]
    if a['seg']==b['seg'] and len(' '.join(a['w']+b['w']))<=64 and (a['b']-a['a']<1.3 or b['b']-b['a']<1.1): a['w']+=b['w'];a['b']=b['b'];caps.pop(k+1)
    else:k+=1
for k,c in enumerate(caps):
    nx=caps[k+1]['a'] if k+1<len(caps) else 1e9
    c['a']=max(0,c['a']-.04); c['b']=min(max(c['b']+.25,c['a']+1.0),nx-.06)
ov=[dict(a=cue(i,c)-.1,b=cue(i,c)-.1+d,big=x,small=y) for i,c,d,x,y in story.O]
json.dump(dict(total=fr(total),st=st,A=A,marks=marks,shots=shots,caps=caps,ov=ov),open('plan.json','w'),ensure_ascii=False)
if __name__=='__main__':
    print('total',round(total/60,2),'min; shots',len(shots),'caps',len(caps),'est segs',sum('est' in a for a in A.values()))
    for s in shots:
        if (s['v'][0]=='c' and not 1.8<=s['dur']<=7.6) or s['dur']<2: print(s['seg'],s['v'][:2],s['dur'])
    print('capchars',max(len(' '.join(c['w'])) for c in caps),'minlen',min(c['b']-c['a'] for c in caps))
