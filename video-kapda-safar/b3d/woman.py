from lib import *
s=reset(samples=22,world=(.03,.035,.045),ws=.5); rnd=random.Random(8)
A=[('red','check'),('white','plain'),('blue','stripe'),('grey','plain'),('mustard','plain'),('teal','plain'),('pink','plain'),('black','plain')]; M=crumples(A)
conc=mat('conc',(.16,.14,.12),.85,bump=.6,scale=7); wall=mat('wall',(.24,.18,.13),.95,bump=.7,scale=4); iron=mat('iron',(.1,.1,.11),.5,.8); dk=mat('dk',(.05,.04,.04),1)
box((0,2,-.13),(16,14,.02),conc); box((0,4.2,2),(16,.2,5),wall); glow=mat('win',(1,.86,.62),1,emit=11); box((1.7,4.08,2.35),(1.5,.05,1.0),glow); [box((1.7+q,4.03,2.35),(.045,.045,1.0),iron) for q in(-.4,0,.4)]
for cx,cy,r,h,n in((-2.3,2.5,1.5,1.5,190),(2.9,2.6,1.4,1.1,150)): heap(M,A,cx,cy,r,h,n,rnd); cone(cx,cy,r,h,dk)
heap(M,A[:1],.05,.95,.4,.16,7,rnd); [inst(rnd.choice(M[A[0]]),(x,y,.24),(rnd.uniform(-.3,.3),rnd.uniform(-.3,.3),rnd.uniform(0,6)),1.05,1) for x,y in((-.34,.42),(.34,.42),(0,.62))]
top=mat('sari',(.10,.24,.30),.9,bump=.3,scale=200,sheen=.3); skin=mat('skin',(.22,.11,.065),.5); body=figure(top,skin,0,.2); [collide(o,20) for o in body]
du=mat('dup',(.62,.10,.12),.9,bump=.25,scale=300,sheen=.5); sh=sheet(1.12,1.22,(0,.14,1.0),du,.022); cloth(sh,None,bend=.05,q=6); me=bake(sh,40); sh.modifiers.clear(); sh.data=me; neck(sh,0,.27); knot(0,.27,du); fin(sh,1); C.scene.frame_set(1); [o.modifiers.clear() for o in body]
bm=beammat(.5); shaft((1.7,3.95,2.4),(-.1,1.3,-.1),1.1,2.2,bm); shaft((1.4,3.9,2.3),(-.9,1.6,-.1),.6,1.5,bm)
area((1.7,3.7,2.4),(0,.2,.5),1.5,330,(1,.80,.52),1.0); area((-2.6,-2.2,2),(0,.2,.5),2.5,42,(.55,.70,1)); du_=lint(420,(-1.8,-1.4,.05),(1.8,2.4,1.9),rnd,(.001,.0036),(1,.9,.76),1.6); c=cam((-1.2,-1.8,.9),(0,.3,.5),46,2.2,1.8)
def u(f,t): e=ez(t); aim(c,(-1.55+.55*t,-1.55-.12*t,.82+.10*t),(.05,.35,.50)); c.data.dof.focus_distance=2.35; du_((f-1)/25)
render('woman',196,u,every=2)
