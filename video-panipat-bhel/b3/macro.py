# close-ups on cloth. python macro.py hole|stain|size|tag
from bale import *
K=[a for a in('hole','stain','size','tag') if a in sys.argv][0]; setup(world=(.14,.14,.15),ws=.8); rnd=random.Random(4); r=np.random.default_rng(2)
knit=f'{H}/tex/knit.png'; f=Image.open(f'{H}/knit_src.png').convert('RGB'); a=np.array(f,float); lo=np.array(f.filter(ImageFilter.GaussianBlur(90)),float); a=np.clip(a/lo*lo.mean((0,1)),0,255); 
if K in('hole','stain'): tint={'hole':(1.25,.62,.42),'stain':(1.45,1.38,1.20)}[K]; a=np.clip(a/a.mean((0,1))*np.array([118,118,118])*tint,0,255)
im=Image.fromarray(a.astype('uint8')); N=im.size
if K=='stain':
    m=Image.new('L',N,0); d=ImageDraw.Draw(m); cx,cy=N[0]*.5,N[1]*.5
    for q in range(3): s0=[1,.45,.3][q]; ox,oy=[(0,0),(N[0]*.17,N[1]*.10),(-N[0]*.16,-N[1]*.12)][q]; P=[(cx+ox+(s0*N[1]*.20*(1+.20*math.sin(3*t+q)+.12*math.sin(7*t+1)))*math.cos(t)*1.2,cy+oy+(s0*N[1]*.20*(1+.2*math.sin(2*t)+.1*math.sin(5*t)))*math.sin(t)) for t in np.linspace(0,6.283,80)]; d.polygon(P,fill=210)
    e=np.array(m.filter(ImageFilter.GaussianBlur(9)),float)/255; ring=np.clip(e-np.array(m.filter(ImageFilter.GaussianBlur(40)),float)/255,0,1); k=(.62*e+.9*ring)[...,None]; im=Image.fromarray(np.clip(np.array(im,float)*(1-k)+np.array(im,float)*np.array([.42,.27,.16])*k,0,255).astype('uint8'))
p=f'{H}/tex/macro_{K}.png'; im.save(p); under=mat('under',(.03,.028,.03),1); cl=mat('cl',img=p,rough=.95,bump=.3,scale=500,sheen=.5)
g=.0019 if K=='hole' else .0035; o=sheet(.62,.42,(0,0,0),cl,g); uv=o.data.uv_layers[0]
for l in o.data.loops: v=o.data.vertices[l.vertex_index].co; uv.data[l.index].uv=(v.x/.62+.5,v.y/.42+.5)
for v in o.data.vertices: x,y=v.co.x,v.co.y; v.co.z=.016*math.sin(x*13+y*9)+.010*math.sin(x*27-y*18+1)+.004*math.sin(x*60+y*41)
if K=='hole':
    import bmesh
    bm=bmesh.new(); bm.from_mesh(o.data); R=lambda t:.040*(1+.22*math.sin(3*t+.6)+.14*math.sin(5*t)+.10*math.sin(11*t)); dl=[fc for fc in bm.faces if (lambda q:math.hypot(q.x/1.35,q.y)<R(math.atan2(q.y,q.x/1.35)))(fc.calc_center_median())]; bmesh.ops.delete(bm,geom=dl,context='FACES')
    for v in bm.verts:
        d=math.hypot(v.co.x/1.35,v.co.y)-R(math.atan2(v.co.y,v.co.x/1.35))
        if d<.02: v.co.z+=.010*math.exp(-max(0,d)/.006); v.co.x+=rnd.uniform(-.0012,.0012); v.co.y+=rnd.uniform(-.0012,.0012)
    bm.to_mesh(o.data); th=mat('yarn',(.40,.15,.085),.95,sheen=.5)
    for k in range(44):   # loose yarn ends round the tear
        t=rnd.uniform(0,6.283); q=R(t); x,y=1.35*q*math.cos(t),q*math.sin(t); cu=bpy.data.curves.new('y','CURVE'); cu.dimensions='3D'; cu.bevel_depth=rnd.uniform(.0004,.0007); sp=cu.splines.new('BEZIER'); sp.bezier_points.add(2); L=rnd.uniform(.008,.030)
        for j,bp in enumerate(sp.bezier_points): w=j/2; bp.co=(x*(1+.0)-math.cos(t+rnd.uniform(-.5,.5))*L*w,y-math.sin(t+rnd.uniform(-.5,.5))*L*w,.016*math.sin(x*13+y*9)+.010*math.sin(x*27-y*18+1)+.008+rnd.uniform(-.008,.007)*w); bp.handle_left_type=bp.handle_right_type='AUTO'
        cu.materials.append(th); C.scene.collection.objects.link(bpy.data.objects.new('y',cu))
    box((0,0,-.05),(1,1,.01),under)
if K=='size': card(label(['6XL'],'l6',420,300,(20,20,22),(240,238,230),170),(0,0,.034),(.02,.03,.10),.13,.092,.006)
if K=='tag':
    q=card(label(['NEW','$ 89'],'l89',300,460,(244,242,236),(20,20,20),118),(0,0,.045),(.06,.05,.22),.075,.115,.010,.5); cyl((-.012,.052,.052),(-.05,.16,.02),.0009,mat('str',(.9,.9,.9),.6))
area((-.5,-.35,.55),(0,0,0),.25,7,(1,.93,.82)); area((.5,.4,.35),(0,0,0),.25,3,(.82,.9,1)); c=cam((0,-.4,.4),(0,0,0),60,.45,3.5); PC()
def u(f,t): aim(c,(-.05+.10*t,-.34+.05*t,.36-.05*t),(0,-.045 if os.environ.get('VERT') else .005,.01)); c.data.dof.focus_distance=Vector(c.location).length
if __name__=='__main__': render('mac_'+K,90,u,every=2)
