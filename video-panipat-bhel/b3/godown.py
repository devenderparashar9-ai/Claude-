# aisle between walls of stacked bales; walk-in camera
from bale import *
setup(samples=12,world=(.10,.10,.11),ws=.7); conc,wall,iron=godown(); rnd=random.Random(8); B=protos(6,40)
for side in(-1,1):
    for r in range(11):
        for h in range(6): clone(rnd.choice(B),(side*(1.18+rnd.uniform(-.05,.05)),-.6+r*1.06+rnd.uniform(-.03,.03),.02+h*.60),math.pi/2+rnd.choice((0,math.pi))+rnd.uniform(-.04,.04))
for r in range(3): 
    for h in range(4): clone(rnd.choice(B),(-1.0+r*1.05,11.6,.02+h*.60),rnd.uniform(-.05,.05))
clone(B[0],(.45,5.6,.02),.5); box((0,12.6,3),(9,.1,7),wall); box((0,5,4.6),(9,20,.05),mat('roof',(.20,.20,.21),.7,.2))
tube=mat('tube',(1,.95,.86),1,emit=14)
for y in(1,4,7,10): box((0,y,4.25),(1.2,.06,.05),tube); area((0,y,4.1),(0,y,0),1.3,95,(1,.94,.84))
area((0,-3,3),(0,3,1),2,160,(.86,.92,1)); du=lint(120,(-.7,-1,.2),(.7,5,3),rnd); c=cam((0,-2.2,1.5),(0,6,1.4),28,4,5); PC()
def u(f,t): aim(c,(-.18+.30*t,-1.9+2.3*t,1.45+.10*t),(.02,7,1.55)); c.data.dof.focus_distance=3.4; du((f-1)/25)
if __name__=='__main__': render('godown',200,u,every=2)
