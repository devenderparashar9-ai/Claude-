# the hero shirt falls into a carton of old clothes
from lib import *
s=reset(samples=22,world=(.12,.11,.10),ws=.6); rnd=random.Random(2); M=crumples([('blue','plain'),('grey','plain'),('white','plain'),('teal','plain'),('mustard','plain')])
flo=mat('flo',(.42,.30,.20),.5,bump=.2,scale=5); card=mat('card',(.50,.33,.19),.85,bump=.3,scale=60); wall=mat('wall',(.62,.55,.47),.9,bump=.15,scale=8)
box((0,0,-.03),(12,12,.02),flo); box((0,2.6,2),(12,.1,5),wall)
W=.5; T=.012
for a,b in(((0,-W,.3),(2*W,T,.6)),((0,W,.3),(2*W,T,.6)),((-W,0,.3),(T,2*W,.6)),((W,0,.3),(T,2*W,.6))): collide(box(a,b,card),8)
for x,r in((-W-.13,-.6),(W+.13,.6)): o=box((x,0,.54),(.30,2*W,T),card); o.rotation_euler=(0,r,0); collide(o,8)
o=box((0,-W-.1,.5),(2*W,.28,T),card); o.rotation_euler=(1.0,0,0)
K=[('blue','plain'),('grey','plain'),('white','plain'),('teal','plain'),('mustard','plain')]
for k in range(26): inst(rnd.choice(M[rnd.choice(K)]),(rnd.uniform(-.16,.16),rnd.uniform(-.16,.16),.12+.28*k/26),(rnd.uniform(-.4,.4),rnd.uniform(-.4,.4),rnd.uniform(0,6)),.8,1)
g=box((0,0,.2),(.96,.96,.56),card); g.hide_render=True; collide(g,30)
h=shirt('red','check',g=.022); h.location=(-.05,.03,1.70); h.rotation_euler=(.55,.35,.5)
for v in h.data.vertices: v.co.z+=.02*math.sin(v.co.x*9+2*math.sin(v.co.y*7))
cloth(h,None,bend=.15,q=8,selfc=True); fin(h,1)
area((-2.6,-1.6,2.6),(0,0,.5),1.4,150,(1,.86,.68)); area((2.4,-1.5,1.6),(0,0,.5),1.6,45,(.66,.8,1)); area((1.5,2,2.6),(0,0,.7),1,60,(1,.9,.8))
c=cam((0,-2.2,1.5),(0,0,.6),38,2.4,2.4)
def u(f,t): aim(c,(-.75+.35*t,-1.95+.25*t,1.42),(0,0,.80-.18*ez(t*2))); c.data.dof.focus_distance=2.1
if __name__=='__main__': render('drop',92,u)
