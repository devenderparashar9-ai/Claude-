import re
def segs(p='script.txt'):
    out=[];ch=st=None
    for l in open(p,encoding='utf8'):
        l=l.strip()
        if not l: continue
        if l[0]=='@': ch,st=l[1:].split(); continue
        out.append(dict(i=len(out)+1,ch=ch,st=st,disp=re.sub(r'\{([^|]*)\|[^}]*\}',r'\1',l),say=re.sub(r'\{[^|]*\|([^}]*)\}',r'\1',l)))
    return out
if __name__=='__main__':
    s=segs(); print(len(s),sum(len(x['say'].split()) for x in s),'words')
    import re as r; print([x['say'] for x in s if r.search('[A-Za-z0-9]',x['say'])])
