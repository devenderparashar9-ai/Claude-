import story,os,collections,re
from parse2 import segs
s={x['i']:x['disp'] for x in segs()}
def chk(a,b,w):
    if isinstance(a,int) and isinstance(b,str) and b not in s[a]: print('MISSING',a,b,w)
info={l.split()[0]:float(l.split()[-1]) for l in open('../info.txt') if len(l.split())>1}
use=collections.defaultdict(list)
for a,b,v in story.V:
    chk(a,b,'V')
    if v[0]=='c':
        use[v[1]].append(v[2]); d=info[str(v[1])]
        if d-v[2]<5.5: print('short',a,v,d)
    else:
        for k,c in v[2].items():
            if isinstance(c,tuple): chk(c[0],c[1],v[1])
for o in story.O: chk(o[0],o[1],'O')
print(sum(map(len,use.values())),'shots',len(use),'clips',{k:v for k,v in use.items() if len(v)>1})
print('unused',[i for i in info if int(i) not in use])
