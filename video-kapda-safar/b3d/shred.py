# toothed rollers pull the hero shirt in and throw out fibre
from lib import *
s=reset(samples=22,world=(.05,.06,.075),ws=.5); rnd=random.Random(6)
st=mat('steel',(.42,.43,.45),.32,1,bump=.25,scale=30); dk=mat('dark',(.07,.075,.085),.5,.8,bump=.4,scale=14); bl=mat('body',(.03,.11,.16),.45,.3,bump=.2,scale=12)
def roller(y,sg):
    V=[];F=[]; n=46; L=1.7; D=30
    for d in range(D):
        x=-L/2+L*(d+.5)/D; w=L/D*.30; b=len(V); K=18
        for z in(-w,w):
            for k in range(K*2): a=(k+(.55*sg if k%2 else 0)+d*.37*2)*math.pi/K; r=.235 if k%2 else .185; V.append((x+z,r*math.cos(a),r*math.sin(a)))
        m=K*2; F+= [(b+k,b+(k+1)%m,b+m+(k+1)%m,b+m+k) for k in range(m)]; F+=[tuple(b+k for k in range(m))[::-1],tuple(b+m+k for k in range(m))]
    me=bpy.data.meshes.new('r'); me.from_pydata(V,[],F); me.materials.append(st); e=bpy.data.objects.new('r',me); C.scene.collection.objects.link(e); bv=e.modifiers.new('b','BEVEL'); bv.width=.003; bv.segments=2; e.location=(0,y,0); k=cyl((-L/2,y,0),(L/2,y,0),.165,dk,40); return e
r1=roller(-.222,1); r2=roller(.222,-1)
box((0,.62,-.1),(2.4,.3,.7),bl,.02); box((0,-.60,-.28),(2.4,.26,.5),bl,.02); [box((x,0,-.05),(.3,1.5,.8),bl,.02) for x in(-1.06,1.06)]; box((0,2.4,.8),(9,.1,5),mat('w',(.13,.11,.10),.9,bump=.5,scale=3))
h=shirt('red','check'); ps=[v.index for v in h.data.vertices if v.co.y>.30 and abs(v.co.x)<.27]
for v in h.data.vertices: v.co.z+=.016*math.sin(v.co.x*29+3*math.sin(v.co.y*8))
h.rotation_euler=(math.pi/2,0,0); C.view_layer.update(); cloth(h,ps,bend=.2,q=6,shrink=-.05); me=bake(h,40); h.modifiers.clear(); h.data=me; C.scene.frame_set(1); base=np.array([v.co for v in me.vertices]); fin(h,1)
red=[mat('f%d'%k,c,1,sheen=.6) for k,c in enumerate(((.42,.02,.02),(.55,.10,.06),(.05,.03,.045),(.75,.60,.42)))]; FL=[]
for k in range(520):   # torn fibre wisps
    cu=bpy.data.curves.new('f','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rnd.uniform(.0006,.0018); cu.bevel_resolution=0; sp=cu.splines.new('POLY'); sp.points.add(7); L=rnd.uniform(.015,.07); p=Vector((0,0,0)); dr=Vector([rnd.uniform(-1,1) for _ in range(3)]).normalized()
    for j in range(8): sp.points[j].co=(*p,1); dr=(dr+Vector([rnd.uniform(-.8,.8) for _ in range(3)])).normalized(); p=p+dr*L/8
    cu.materials.append(rnd.choice(red)); o=bpy.data.objects.new('f',cu); C.scene.collection.objects.link(o); FL.append((o,rnd.uniform(-.42,.42),rnd.uniform(0,2.2),rnd.uniform(-.5,.5),rnd.uniform(-1.0,.25),rnd.uniform(.7,2.0),[rnd.uniform(-5,5) for _ in range(3)]))
area((-1.8,-1.7,2.0),(0,0,.1),.9,130,(1,.84,.64)); area((1.9,-1.2,1.3),(0,0,.2),1.0,60,(.55,.75,1)); area((0,1.5,2.2),(0,0,.3),1.6,90,(1,.7,.45),.4); c=cam((0,-1.7,1.0),(0,0,.2),40,1.9,2.6)
def u(f,t):
    T=(f-1)/25; r1.rotation_euler=(-T*2.6,0,0); r2.rotation_euler=(T*2.6,0,0); dz=.62-.145*T; jit=.006*math.sin(T*31)
    me=h.data; co=base.copy(); z=co[:,1]+dz; k=np.clip((.30-z)/.30,0,1); co[:,2]=co[:,2]*(1-k)+jit*k+.03*k*np.sin(co[:,0]*42+T*3)*(1-k); co[:,0]*=1-.10*k**2; me.vertices.foreach_set('co',co.ravel()); 
    if me.shape_keys: [kb.data.foreach_set('co',co.ravel()) for kb in me.shape_keys.key_blocks]
    me.update(); h.location=(0,0,dz)
    for o,x,h0,vx,vy,vz,w in FL: q=(T+h0)%2.2; o.location=(x+vx*q*.6,-.03+vy*q*.7,.10+vz*q*(1-.45*q)*.8) if T+h0>=.0 else (0,0,-9); o.rotation_euler=[a*q for a in w]
    aim(c,(-.55+.7*t,-1.62+.28*t,1.02-.12*t),(0,0,.17)); c.data.dof.focus_distance=1.75-.2*t
render('shred',128,u)
