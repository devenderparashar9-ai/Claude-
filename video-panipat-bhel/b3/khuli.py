# the wires are cut, the bale swells and clothes spill out
from bale import *
s=setup(samples=12,world=(.12,.12,.13),ws=.9); conc,wall,iron=godown(); rnd=random.Random(11); M=crumples([('red','check'),('blue','stripe'),('white','plain'),('mustard','plain'),('green','check'),('denim','plain'),('beige','plain'),('navy','plain'),('teal','plain')]); b=Bale(7); b.o.location=(0,0,.02); b.o.rotation_euler=(0,0,.2); b.wire(); W=[(o,p) for o,p in b.W_]
K=list(M); I=[]
for k in range(34):
    a=rnd.uniform(0,6.283); r=rnd.uniform(.05,.95) if k<24 else rnd.uniform(0,.3); ex,ey=r*math.cos(a)*1.15,r*math.sin(a)*.95-.12; on=abs(ex)<.5 and abs(ey)<.32; z=(.76+rnd.uniform(-.06,.08)) if on else .025
    I.append((inst(rnd.choice(M[K[k%len(K)]]),(0,0,-9),(0,0,0),.62),Vector((ex*.25,ey*.25,.45)),Vector((ex,ey,z)),1.45+rnd.uniform(0,1.5),[rnd.uniform(-1,1)*(.45 if on else .05),rnd.uniform(-1,1)*(.45 if on else .05),rnd.uniform(0,6)]))
area((-1.8,-2.2,2.6),(0,0,.4),1.4,230,(1,.92,.80)); area((2.4,-.8,2.0),(0,0,.3),1,100,(.82,.89,1)); area((0,1,3.6),(0,2.5,1),2,150,(1,.88,.72)); box((0,3,2.5),(14,.1,5.5),wall); B=protos(2,40)
for r in range(6): [clone(rnd.choice(B),(-2.8+r*1.12,2.3,.02+k*.6),0) for k in range(3)]
du=lint(70,(-1.2,-.6,.1),(1.2,1,1.8),rnd,(.0008,.0022)); c=cam((0,-3,1.1),(0,0,.4),38,2.6,4.5); PC(); CUT=(.55,.85,1.10,1.35)
def u(f,t):
    T=(f-1)/25; n=sum(T>x for x in CUT)/4; L=sum(ez((T-x)/.35)*(1+.25*math.exp(-3*max(0,T-x))*math.sin(9*max(0,T-x))) for x in CUT)/4; V=b.warp(b.V0,1.6*L,1-.75*L); V[:,2]*=1+.16*L; b.me.vertices.foreach_set('co',V.ravel()); b.me.update()
    for k,(o,p) in enumerate(W):
        q=T-CUT[k//2]; 
        if q<=0: continue
        o.location=(0,-.9*min(q,.5),max(-.0,.10*q)-.55*q*q); o.scale=(1,1+.9*min(q,.5),max(.12,1-1.3*q)); o.rotation_euler=(-.9*min(q,.7),.3*min(q,.7)*(1 if k%2 else -1),0); o.hide_render=q>1.1
    for o,a,e,t0,w in I:
        q=(T-t0)/.62
        if q<=0: o.location=(0,0,-9); continue
        q=min(1,q); o.location=a.lerp(e,q)+Vector((0,0,.55*4*q*(1-q)*.5)); o.rotation_euler=[w[0]*(2.6-1.6*q),w[1]*(2.6-1.6*q),w[2]+1.2*(1-q)]
    du(T); aim(c,(.35-.45*t,-3.15+.45*t,1.35),(0,0,.50)); c.data.dof.focus_distance=2.5-.4*t
if __name__=='__main__': render('khuli',130,u,every=1 if 0 else 2)
