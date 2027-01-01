# three bales with grade cards; camera slides from A to B
from bale import *
setup(samples=12,world=(.10,.10,.11),ws=.9); conc,wall,iron=godown(); rnd=random.Random(5); B=protos(3,70)
for k,(x,t) in enumerate(((-1.25,['A']),(0,['B','₹5,000']),(1.25,['C']))):
    o=clone(B[k],(x,0,.02),rnd.uniform(-.12,.12)); card(label(t,f'g{k}',460,300,fs=190 if len(t)==1 else 118,bg=(244,196,48) if k==1 else (238,232,214)),(0,-.392,.30),(1.5,0,0),.30,.196,par=o)
for r in range(7):
    for h in range(3): clone(rnd.choice(B),(-3.3+r*1.12,1.9,.02+h*.6),rnd.uniform(-.05,.05))
box((0,3,2.5),(14,.1,5.5),wall); area((-1.6,-2.4,2.6),(0,0,.3),1.8,260,(1,.92,.80)); area((2.6,-1.5,2.2),(0,0,.3),1.2,120,(.82,.89,1)); area((0,.8,4),(0,2,1),3,200,(1,.88,.72)); c=cam((0,-3,1),(0,0,.3),40,2.6,4); PC()
def u(f,t): e=ez(t); aim(c,(-1.0+1.05*e,-2.9+.95*e,.85-.10*e),(-.75+.75*e,0,.33)); c.data.dof.focus_distance=2.5-.9*e
if __name__=='__main__': render('grade',170,u,every=2)
