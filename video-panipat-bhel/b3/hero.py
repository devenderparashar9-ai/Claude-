# sealed bale on a godown floor; slow push-in
from bale import *
setup(world=(.10,.10,.11),ws=.9); conc,wall,iron=godown(); rnd=random.Random(3)
b=Bale(7); b.wire(); b.o.location=(0,0,.02); b.o.rotation_euler=(0,0,.38)
card(label(['60 KG'],'kg60',420,220,fs=130),(.16,-.385,.36),(1.45,.06,.05),.17,.09,par=b.o); B=protos(4)
for row in range(7):
    for h in range(4): clone(rnd.choice(B),(-3.3+row*1.12+rnd.uniform(-.03,.03),2.5+rnd.uniform(-.05,.05)+h*.03,.02+h*.60),rnd.choice((0,math.pi))+rnd.uniform(-.04,.04))
box((0,3.6,2.5),(14,.1,5.5),wall); area((-2.0,-2.0,2.6),(0,0,.3),1.4,210,(1,.92,.80)); area((2.6,-.3,2.0),(0,0,.3),1.0,90,(.80,.88,1)); area((0,1.0,4.2),(0,2.6,1.2),3,260,(1,.88,.72)); du=lint(60,(-1.5,-2,.1),(1.5,1,1.8),rnd); c=cam((0,-3,1),(0,0,.3),42,2.4,3.2); PC()
def u(f,t): aim(c,(.60-.95*t,-2.45+.65*t,.95-.22*t),(0,.02,.30)); c.data.dof.focus_distance=(Vector(c.location)-Vector((0,-.3,.3))).length; du((f-1)/25)
if __name__=='__main__': render('hero',180,u,every=2)
