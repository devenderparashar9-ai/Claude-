import re,os
H=os.path.dirname(os.path.abspath(__file__))
def segs():
    out=[];ch=None
    for l in open(H+'/script.txt',encoding='utf8'):
        l=l.strip()
        if not l: continue
        if l[0]=='@': ch=l[1:].split()[0]; continue
        toks=[]   # (display, say, space_before)
        for m in re.finditer(r'(\s*)(\{([^|}]*)\|([^}]*)\}([^\s{]*)|[^\s{]+)',l):
            if m[3] is not None: toks.append((m[3]+m[5],m[4]+m[5]))
            else: toks.append((m[2],m[2]))
        out.append(dict(i=len(out)+1,ch=ch,toks=toks,disp=' '.join(t[0] for t in toks),say=' '.join(t[1] for t in toks)))
    return out
if __name__=='__main__':
    for s in segs(): print(s['i'],s['ch'],s['disp'])
