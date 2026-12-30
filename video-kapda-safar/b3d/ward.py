from lib import *; import lib
s=reset(samples=24,world=(.05,.045,.04),ws=.35)
wood=mat('wood',(.16,.085,.045),.45,bump=.3,scale=9); st=mat('st',(.75,.75,.76),.25,1)
box((0,.75,1),(3.4,.05,2.6),wood); box((-1.55,.2,1),(.05,1.2,2.6),wood); box((1.55,.2,1),(.05,1.2,2.6),wood); box((0,.2,-.02),(3.2,1.2,.05),wood); box((0,.2,2.15),(3.2,1.2,.05),wood)
cyl((-1.55,.25,1.72),(1.55,.25,1.72),.016,st)
def hang(x,name,style,rot,seed):
    o=shirt(name,style); ps=[v.index for v in o.data.vertices if v.co.y>.37-.16*max(0,abs(v.co.x)-.1)/.14 and abs(v.co.x)<.26]
    for v in o.data.vertices: v.co.z+=.012*math.sin(v.co.x*31+seed+3*math.sin(v.co.y*7))*math.cos(v.co.y*13+seed)
    o.rotation_euler=(math.pi/2,0,rot); o.location=(x,.25,1.15); C.view_layer.update(); cloth(o,ps,bend=.22,q=6,shrink=-.055); me=bake(o,45); o.modifiers.clear(); o.vertex_groups.clear(); o.data=me; fin(o,1)
    C.scene.frame_set(1)
    # hanger
    R_=lambda p:o.matrix_world@Vector(p); cyl(R_((0,.385,0)),R_((.22,.355,0)),.009,wood,12); cyl(R_((0,.385,0)),R_((-.22,.355,0)),.009,wood,12); cyl(R_((0,.385,0)),R_((0,.56,0)),.0035,st,10)
    return o
hero=hang(0,'red','check',.12,1)
for x,n,k,r in((-1.2,'grey','plain',1.25),(-.98,'white','plain',1.3),(-.75,'blue','stripe',1.2),(.75,'black','plain',1.85),(.98,'teal','plain',1.9),(1.2,'white','stripe',1.8)): hang(x,n,k,r,x*9)
c=cam((0,-2.2,1.2),(0,.25,1.2),42,2.4,2.0)
k=area((-1.6,-1.8,2.6),(0,.2,1.1),.8,95,(1,.86,.68)); area((1.8,-1.2,1.6),(0,.2,1.1),1,14,(.6,.75,1)); area((0,-.2,2.1),(0,.25,1.2),1.2,16,(1,.8,.6),.2)
def u(f,t): aim(c,(-.35+.45*t,-2.5+.85*ez(t),1.15+.12*t),(0,.25,1.2)); c.data.dof.focus_distance=2.75-.85*ez(t); k.data.energy=12+110*ez(t*2.2)
render('ward',104,u,every=2)
