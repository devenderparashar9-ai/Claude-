# press test with a gloved fist. python press.py tight|loose
from bale import *
LO='loose' in sys.argv; setup(world=(.10,.10,.11),ws=.8); conc,wall,iron=godown(); rnd=random.Random(6); b=Bale(7 if not LO else 15); b.o.location=(0,0,.02); b.wire(.9*LO,bow=[.05*LO]*4); hs=[hand(True) for _ in range(2)]; B=protos(2,40)
for r in range(6): [clone(rnd.choice(B),(-2.8+r*1.12,1.9,.02+k*.6),0) for k in range(3)]
box((0,3,2.5),(14,.1,5.5),wall); area((-1.4,-1.8,2.2),(0,0,.4),1,110,(1,.93,.82)); area((1.6,-1.2,1.3),(0,0,.4),.7,40,(.8,.88,1)); area((0,.9,3.4),(0,1.8,.8),2,110,(1,.88,.72)); c=cam((0,-2,1.2),(0,0,.5),42,2,4); PC()
def u(f,t):
    T=(f-1)/25; p=ez(T/.7)*(0 if T<0 else 1); q=max(0,math.sin((T-.8)*2.6)) if T>.8 else 0; d=(.15 if LO else .004)*q; b.pose(.9*LO,1,d); top=b.HH*(1+.09*LO)+.02+.035-d*.93
    for k,h in enumerate(hs): h.location=(-.02+.17*k+(.10 if k else 0)*0,-.02-.10*0,top+.045+.22*(1-p)); h.rotation_euler=(0,1.12,1.45+.14*(k*2-1))
    aim(c,(.95-.22*t,-1.75+.18*t,1.12),(.03,-.02,.44)); c.data.dof.focus_distance=1.9
if __name__=='__main__': render('press_'+('loose' if LO else 'tight'),100,u,every=2)
