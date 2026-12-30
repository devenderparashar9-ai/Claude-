# pay-off: a blanket in the same check settles over a person on a cold night
from lib import *
s=reset(samples=22,world=(.02,.035,.075),ws=.9); rnd=random.Random(9)
gr=mat('gr',(.17,.13,.09),.95,bump=1,scale=5); collide(box((0,0,-.03),(14,14,.02),gr),15); tent=mat('tent',(.62,.62,.58),.9,bump=.3,scale=8)
for x,y,r in((-2.7,4.6,1.15),(1.1,6.0,1.5),(4.3,5.0,.6)):
    me=bpy.data.meshes.new('t'); V=[(-1.1,-1.3,0),(1.1,-1.3,0),(0,-1.3,1.55),(-1.1,1.3,0),(1.1,1.3,0),(0,1.3,1.5)]; me.from_pydata(V,[],[(0,3,5,2),(1,2,5,4),(3,4,5),(0,2,1)]); me.materials.append(tent); o=bpy.data.objects.new('t',me); C.scene.collection.objects.link(o); o.location=(x,y,-.02); o.rotation_euler=(0,0,r)
    d=bpy.data.lights.new('p','POINT'); d.energy=9; d.color=(1,.6,.28); o=bpy.data.objects.new('p',d); C.scene.collection.objects.link(o); o.location=(x-.5,y-1.9,.5)
top=mat('sw',(.09,.12,.15),.95,bump=.4,scale=150,sheen=.3); skin=mat('skin',(.17,.09,.055),.55); body=figure(top,skin,0,0); cap=mat('cap',(.20,.17,.14),.95,bump=1,scale=90,sheen=.5)
bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=.128,location=(0,.085,.85)); cp=C.object; cp.scale=(.86,.95,1.06); cp.data.materials.append(cap); bpy.ops.object.shade_smooth(); [collide(o,25) for o in body+[cp]]
cp.data=cp.data.copy(); bpy.ops.mesh.primitive_torus_add(major_radius=.121,minor_radius=.017,location=(0,.088,.80)); C.object.data.materials.append(cap); C.object.scale=(.93,1.03,1.3); bpy.ops.object.shade_smooth()
bk=mat('bk',img=tex('red','check'),rough=.97,bump=.9,scale=170,sheen=.6)
nu,nv=74,40; V=[];F=[];UV=[]   # blanket wrapped round the shoulders, open at the front
for j in range(nv+1):
    for i in range(nu+1):
        th=(i/nu*2-1)*2.75; q=j/nv; r=1+1.15*q; V.append(((.212+.03*math.sin(i*1.1)*q)*math.sin(th)*r,.07-.165*math.cos(th)*(1+1.6*q),.665-.045*abs(math.sin(th))-.80*q+.02*math.sin(i*.9)*q)); UV.append((i/nu*1.75,1-q*.82))
F=[(j*(nu+1)+i,(j+1)*(nu+1)+i,(j+1)*(nu+1)+i+1,j*(nu+1)+i+1) for j in range(nv) for i in range(nu)]; me=bpy.data.meshes.new('bl'); me.from_pydata(V,[],F); u_=me.uv_layers.new()
for k in me.loops: u_.data[k.index].uv=UV[k.vertex_index]
me.materials.append(bk); me.polygons.foreach_set('use_smooth',[True]*len(F)); sh=bpy.data.objects.new('bl',me); C.scene.collection.objects.link(sh); cloth(sh,list(range(nu+1)),bend=.4,q=8,mass=.3,shrink=-.03); me=bake(sh,34); sh.modifiers.clear(); sh.data=me; C.scene.frame_set(1); [o.modifiers.clear() for o in body+[cp]]
so=sh.modifiers.new('sol','SOLIDIFY'); so.thickness=.016; so.offset=1; fin(sh,1)
L=bpy.data.lights.new('fire','POINT'); L.color=(1,.45,.14); L.shadow_soft_size=.25; fo=bpy.data.objects.new('fire',L); C.scene.collection.objects.link(fo); fo.location=(-1.25,.75,.35)
area((2.4,-2.2,2.8),(0,0,.5),1.6,75,(.45,.62,1)); area((-2.2,-1.8,1.5),(0,0,.5),1.2,26,(1,.72,.45)); em=lint(70,(-1.8,.2,.1),(1.4,3,1.9),rnd,(.0015,.004),(1,.36,.08),14); c=cam((1.2,-1.9,.9),(0,0,.5),42,2.2,2.0)
def u(f,t): e=ez(t); aim(c,(1.25-.85*e,-2.0+.12*t,.92+.05*t),(0,.05,.50)); c.data.dof.focus_distance=2.25; L.energy=105*(1+.14*math.sin(f*.9)+.10*math.sin(f*2.3)); em((f-1)/25)
render('blanket',156,u,every=2)
