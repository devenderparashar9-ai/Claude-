# colour-sorted mountains of clothes, a worker at the foot. python mount.py -- [frame]
from lib import *
s=reset(samples=20,world=(.10,.10,.11),ws=.5); rnd=random.Random(4)
A=[('red','check'),('red','plain'),('pink','plain'),('orange','plain'),('pink','stripe')]; B=[('blue','plain'),('blue','stripe'),('teal','plain'),('blue','check')]; W=[('white','plain'),('white','stripe'),('grey','plain')]; D=[('mustard','plain'),('mustard','check'),('orange','stripe'),('green','plain')]; K=[('black','plain'),('purple','plain'),('grey','stripe'),('green','check')]
M=crumples(sorted(set(A+B+W+D+K)))
conc=mat('conc',(.30,.27,.24),.9,bump=.6,scale=6); dk=mat('dk',(.05,.04,.04),1); wall=mat('wall',(.36,.30,.24),.9,bump=.5,scale=3); iron=mat('iron',(.2,.2,.21),.5,.8)
box((0,4,-.13),(30,30,.02),conc); box((0,11,3.5),(30,.2,8),wall)
for x in(-7,-2.3,2.3,7): box((x,10.7,3.5),(.25,.25,8),iron)
glow=mat('win',(1,.88,.68),1,emit=7)
for x in(-4.6,0,4.6): box((x,10.8,5.2),(2.6,.05,1.3),glow); [box((x+q,10.75,5.2),(.05,.05,1.3),iron) for q in(-.65,0,.65)]
for cols,cx,cy,r,h,n in((A,-2.9,4.6,2.3,3.0,430),(B,2.9,4.9,2.4,3.2,430),(W,0,7.8,2.4,2.9,300),(D,-6.8,7.2,2.6,3.0,240),(K,6.9,7.4,2.6,3.2,240)): heap(M,cols,cx,cy,r,h,n,rnd); cone(cx,cy,r,h,dk)
heap(M,A[:2],-1.05,2.0,.55,.35,16,rnd); heap(M,B[:2],1.2,2.05,.55,.35,16,rnd)
top=mat('sari',(.55,.16,.10),.9,bump=.3,scale=200,sheen=.3); skin=mat('skin',(.20,.10,.06),.55)
body=figure(top,skin,0,2.0); [collide(o,20) for o in body]; du=mat('dup',(.85,.52,.10),.9,bump=.25,scale=300,sheen=.4)
sh=sheet(1.12,1.22,(0,1.94,1.0),du,.022); cloth(sh,None,bend=.05,q=6); me=bake(sh,38); sh.modifiers.clear(); sh.data=me; neck(sh,0,2.07); knot(0,2.07,du); fin(sh,1); C.scene.frame_set(1); [o.modifiers.clear() for o in body]
bm=beammat(.55); [shaft((x,10.4,5.4),(x*.75+1.0,2.2,0),1.6,4.0,bm) for x in(-4.6,0,4.6)]
area((0,9.5,5.6),(0,2,0),6,900,(1,.80,.52),1.5); area((-5,-3,5),(0,4,.8),4,260,(.72,.82,1)); area((3.5,-1.5,3),(0,3,.6),2,90,(1,.82,.62))
fall=[(inst(rnd.choice(M[rnd.choice(A+B)]),(0,0,0),(0,0,0),1.1,1),rnd.choice((-2.9,2.9))+rnd.uniform(-.8,.8),4.2+rnd.uniform(-.6,.4),rnd.uniform(0,3),[rnd.uniform(-2,2) for _ in range(3)]) for _ in range(9)]
du_=lint(150,(-3,-.8,.1),(3,4,3),rnd); c=cam((0,-2,1),(0,3,1),30,4.0,2.4)
def u(f,t):
    T=(f-1)/25; e=ez(t); aim(c,(-.9+1.5*t,-2.6+1.5*e,1.75-.45*e),(0,3.2,1.15+.12*t)); c.data.dof.focus_distance=4.7-1.4*e; du_(T)
    for o,x,y,h,w in fall: q=(T+h)%3; o.location=(x,y,5.4-1.3*q*q if q<1.55 else -9); o.rotation_euler=[a*(q+1) for a in w]
if __name__=='__main__': render('mount',172,u,every=2)
