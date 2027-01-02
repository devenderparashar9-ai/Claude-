# finger test. python taar.py tight|loose
from bale import *
LO='loose' in sys.argv; setup(world=(.10,.10,.11),ws=.8); conc,wall,iron=godown(); rnd=random.Random(6)
b=Bale(7 if not LO else 15); b.pose(.8 if LO else 0); b.o.location=(0,0,.02); h=hand(); B=protos(2,40)
for r in range(6): [clone(rnd.choice(B),(-2.8+r*1.12,1.7,.02+k*.6),0) for k in range(3)]
box((0,3,2.5),(14,.1,5.5),wall); area((-1.1,-1.5,1.5),(0,-.3,.35),.7,46,(1,.93,.82)); area((1.3,-1.2,.9),(0,-.3,.35),.5,16,(.8,.88,1)); area((0,.9,3),(0,1.6,.8),2,90,(1,.88,.72)); c=cam((-.1,-1.2,.6),(0,-.3,.33),48,.9,4); PC(); X=b.wires[1]; Y=-b.W/2-.024
def u(f,t):
    for o,_ in b.W_: bpy.data.objects.remove(o)
    T=(f-1)/25; bow=[.006+.004*LO]*4
    if LO:   # finger slides under, then lifts the wire away
        a=ez((T-.5)/1.1); p=ez((T-2.0)/1.3); pull=.085*p+.006*math.sin(T*5)*p; bow[1]=.050*a+.022+pull*1.12; hx=X-.10+.150*a; hy=Y+.004-pull*.95; rz=-.05
    else:    # finger pushes twice against a wire that will not move
        a=ez((T-.4)/.8); k=max(0,math.sin(max(0,T-1.5)*4.4))*.012; hx=X-.11+.094*a-.010+k*.55; hy=Y-.030+.012*a; rz=.16; bow[1]=.004+.0015*math.sin(T*60)*math.exp(-3*((T-1.9)%1.4))*(T>1.9)
    b.wire(.8 if LO else 0,bow=bow); h.location=(hx,hy,.345); h.rotation_euler=(.5,.12,rz); aim(c,(-.30+.10*t,-1.18+.12*t,.52),(X+.03,-.30,.335)); c.data.dof.focus_distance=.86-.10*t
if __name__=='__main__': render('taar_'+('loose' if LO else 'tight'),110 if not LO else 120,u,every=2)
