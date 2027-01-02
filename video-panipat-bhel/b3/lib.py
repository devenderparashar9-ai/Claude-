# shared 3D kit (Blender/Cycles): cloth shirt, materials, lights, camera, render
import bpy,sys,os,math,random,numpy as np
from mathutils import Vector
from PIL import Image,ImageDraw
H=os.path.dirname(os.path.abspath(__file__)); C=bpy.context
PAL={'red':((176,28,30),(238,222,198)),'blue':((32,62,120),(206,218,232)),'green':((34,92,66),(214,226,205)),'mustard':((205,140,28),(246,226,180)),'grey':((78,80,86),(190,192,196)),'white':((226,224,218),(200,204,210)),'black':((26,26,30),(70,70,78)),'pink':((205,96,122),(246,214,220)),'teal':((24,120,130),(210,236,236)),'purple':((88,48,120),(214,200,226)),'orange':((214,88,30),(250,220,190))}
def tex(name,style='check'):
    p=f'{H}/tex/{name}_{style}.png'
    if os.path.exists(p): return p
    a,b=[np.array(x,float) for x in PAL[name]]; N=1536; y,x=np.mgrid[0:N,0:N]
    if style=='check':
        s=N//18; u=((x//(s//2))%2).astype(float); v=((y//(s//2))%2).astype(float); k=(u+v)/2; im=a*(1-k[...,None]*.88)+b*(k[...,None]*.88)
        if name=='red':   # hero flannel: deep red, charcoal bars, thin cream lines
            P=N//5; bu=((x%P)<P*.34).astype(float); bv=((y%P)<P*.34).astype(float); dk=np.array((34,26,34.)); im=np.ones((N,N,3))*np.array((178,24,26.)); k=((bu+bv)/2)[...,None]; im=im*(1-k*.86)+dk*k*.86
            for d in(x,y): l=abs((d%P)-P*.67)<5; im[l]=im[l]*.3+np.array((240,214,170.))*.7
        else:
            for d,ax in((x,0),(y,0)):
                l=(d%(s*3)<6); im[l]=im[l]*.35
    elif style=='stripe': k=((x//(N//60))%3==0)[...,None]; im=np.where(k,b,a)
    else: im=np.ones((N,N,3))*a
    im*= (1+.05*np.sin(x*2.1)+.05*np.sin(y*2.1))[...,None]; im*=1+np.random.default_rng(3).normal(0,.03,(N,N,1))
    Image.fromarray(np.clip(im,0,255).astype('uint8')).save(p); return p
def front(name,style):   # front panel: placket, buttons, pocket stitched on
    p=f'{H}/tex/{name}_{style}_f.png'
    if os.path.exists(p): return p
    im=Image.open(tex(name,style)).convert('RGB'); d=ImageDraw.Draw(im); N=im.width; dark=tuple(int(c*.45) for c in PAL[name][0])
    d.rectangle([N//2-34,0,N//2+34,N],outline=dark,width=5); d.rectangle([N//2-28,0,N//2+28,N],outline=tuple(int(c*.8) for c in PAL[name][0]),width=2)
    for k in range(7): cy=250+k*165; d.ellipse([N//2-17,cy-17,N//2+17,cy+17],fill=(240,234,220),outline=(90,80,70),width=4); [d.ellipse([N//2+q-3,cy+r-3,N//2+q+3,cy+r+3],fill=(60,50,45)) for q in(-5,5) for r in(-5,5)]
    d.polygon([(890,470),(1080,470),(1080,660),(985,700),(890,660)],outline=dark,width=6); d.line([(890,500),(1080,500)],fill=dark,width=4)
    im.save(p); return p
def mat(name,base=(.8,.8,.8),rough=.8,metal=0,img=None,bump=0,scale=1,sheen=0,emit=0):
    m=bpy.data.materials.new(name); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; b.inputs['Base Color'].default_value=(*base,1); b.inputs['Roughness'].default_value=rough; b.inputs['Metallic'].default_value=metal
    if sheen: b.inputs['Sheen Weight'].default_value=sheen
    if emit: b.inputs['Emission Color'].default_value=(*base,1); b.inputs['Emission Strength'].default_value=emit
    if img: t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(img,check_existing=True); l.new(t.outputs[0],b.inputs['Base Color'])
    if bump:
        z=n.new('ShaderNodeTexNoise'); z.inputs['Scale'].default_value=scale; z.inputs['Detail'].default_value=6 if not img else 2; u=n.new('ShaderNodeBump'); u.inputs['Strength'].default_value=bump; u.inputs['Distance'].default_value=.01; l.new(z.outputs[0],u.inputs['Height']); l.new(u.outputs[0],b.inputs['Normal'])
        if not img:
            r=n.new('ShaderNodeMix'); r.data_type='RGBA'; r.inputs[6].default_value=(*[c*.55 for c in base],1); r.inputs[7].default_value=(*base,1); l.new(z.outputs[0],r.inputs[0]); l.new(r.outputs[2],b.inputs['Base Color'])
    return m
def clothmats(name,style):
    k=f'{name}_{style}'
    if k in bpy.data.materials: return [bpy.data.materials[k],bpy.data.materials[k+'f']]
    return [mat(k,img=tex(name,style),rough=.92,bump=.25,scale=400,sheen=.35),mat(k+'f',img=front(name,style),rough=.92,bump=.25,scale=400,sheen=.35)]
# shirt outline (m), y up; right half then mirrored
R=[(0,-.40),(.27,-.40),(.265,0),(.275,.17),(.40,-.02),(.60,-.27),(.70,-.18),(.52,.12),(.36,.33),(.245,.385),(.085,.42)]
OUT=R+[(-x,y) for x,y in R[::-1] if x>0]
def inside(P,x,y):
    c=False;n=len(P)
    for i in range(n):
        (a,b),(e,f)=P[i],P[i-1]
        if (b>y)!=(f>y) and x<(e-a)*(y-b)/(f-b)+a: c=not c
    return c
def near(P,x,y):
    best=(9,x,y,0)
    for i in range(len(P)):
        (a,b),(e,f)=P[i],P[(i+1)%len(P)]; dx,dy=e-a,f-b; t=max(0,min(1,((x-a)*dx+(y-b)*dy)/(dx*dx+dy*dy))); q=(a+t*dx,b+t*dy); d=math.hypot(q[0]-x,q[1]-y)
        if d<best[0]: best=(d,*q,i)
    return best
def shirt(name='red',style='check',g=.022,gap=.012,collar=True):
    nx=int(1.5/g);ny=int(.9/g); X0=-g*nx/2; Y0=-.41; cells=[(i,j) for i in range(nx) for j in range(ny) if inside(OUT,X0+(i+.5)*g,Y0+(j+.5)*g)]
    ids={};co=[]
    def v(i,j,s):
        k=(i,j,s)
        if k not in ids: ids[k]=len(co); co.append([X0+i*g,Y0+j*g,s*gap])
        return ids[k]
    F=[];M=[]; edges={}
    for i,j in cells:
        q=[(i,j),(i+1,j),(i+1,j+1),(i,j+1)]; F.append([v(a,b,1) for a,b in q]); M.append(1); F.append([v(a,b,-1) for a,b in q[::-1]]); M.append(0)
        for k in range(4): e=(q[k],q[(k+1)%4]); edges[e]=1
    bd=[e for e in edges if (e[1],e[0]) not in edges]; edge={}
    for e in bd:
        for p in e: 
            if p not in edge:
                d,x,y,s=near(OUT,X0+p[0]*g,Y0+p[1]*g); edge[p]=s
                for z in(1,-1): co[ids[(*p,z)]][:2]=[x,y]
    n=len(OUT); op={0,n-1,5,n-1-6}; neck=[]
    for a,b in bd:
        s=near(OUT,(co[ids[(*a,1)]][0]+co[ids[(*b,1)]][0])/2,(co[ids[(*a,1)]][1]+co[ids[(*b,1)]][1])/2)[3]
        if s==len(R)-1: neck.append((a,b)); continue
        if s in op: continue
        F.append([ids[(*b,1)],ids[(*a,1)],ids[(*a,-1)],ids[(*b,-1)]]); M.append(0)
    for a,b in neck:   # shape the neckline, then add stand and folded collar
        pass
    nk=sorted({p for e in neck for p in e}); 
    for p in nk:
        x=co[ids[(*p,1)]][0]; co[ids[(*p,1)]][1]=.42-.075*max(0,1-(x/.085)**2)**.5; co[ids[(*p,-1)]][1]=.42-.018*max(0,1-(x/.085)**2)
    if collar:
        up={}
        def ring(p,s,k):
            q=(p,s,k)
            if q not in up:
                b=co[ids[(*p,s)]]; x=b[0]; f=[(1.06,.034,.012),(1.12,.036,.020),(1.42,-.022,.040)][k]; up[q]=len(co); co.append([x*f[0],b[1]+f[1]+(-.018*(1-abs(x)/.085) if s==1 and k==2 else 0),b[2]+s*f[2]])
            return up[q]
        for a,b in neck:
            for s in(1,-1):
                r=[(ids[(*a,s)],ids[(*b,s)])]+[(ring(a,s,k),ring(b,s,k)) for k in range(3)]
                for (p,q),(t,u) in zip(r,r[1:]): F.append([p,q,u,t] if s==1 else [q,p,t,u]); M.append(0)
        ends=[nk[0],nk[-1]]
        for p in ends:
            for k in range(2): F.append([ring(p,1,k),ring(p,-1,k),ring(p,-1,k+1),ring(p,1,k+1)]); M.append(0)
    me=bpy.data.meshes.new('shirt'); me.from_pydata([(x,y,z) for x,y,z in co],[],F); uv=me.uv_layers.new()
    for l in me.loops: x,y,_=co[l.vertex_index]; uv.data[l.index].uv=(x/1.1+.5,(y+.62)/1.1)
    for m in clothmats(name,style): me.materials.append(m)
    me.polygons.foreach_set('material_index',M); me.polygons.foreach_set('use_smooth',[True]*len(F)); me.validate(); me.update()
    o=bpy.data.objects.new('shirt',me); C.scene.collection.objects.link(o); return o
def cloth(o,pin=None,mass=.18,bend=.35,q=7,pressure=0,selfc=False,shrink=0):
    m=o.modifiers.new('cloth','CLOTH'); s=m.settings; s.quality=q; s.mass=mass; s.tension_stiffness=s.compression_stiffness=12; s.shear_stiffness=5; s.bending_stiffness=bend; s.air_damping=1.4; s.shrink_min=shrink
    c=m.collision_settings; c.distance_min=.006; c.use_self_collision=selfc; c.self_distance_min=.004; c.collision_quality=3
    if pin is not None: g=o.vertex_groups.new(name='pin'); g.add(pin,1,'ADD'); s.vertex_group_mass='pin'
    return m
def collide(o,f=12): m=o.modifiers.new('col','COLLISION'); o.collision.cloth_friction=f; o.collision.thickness_outer=.008; return o
def fin(o,sub=1,th=.0018):
    if sub: a=o.modifiers.new('ss','SUBSURF'); a.levels=0; a.render_levels=sub
    return o
def bake(o,frames):
    every=int(os.environ.get('EV',every)); fa=int(os.environ.get('FA',1)); fb=int(os.environ.get('FB',frames))
    for f in range(fa,fb+1): C.scene.frame_set(f)
    me=bpy.data.meshes.new_from_object(o.evaluated_get(C.evaluated_depsgraph_get())); return me
def reset(w=1280,h=720,samples=20,world=(.02,.022,.028),ws=1,fps=25):
    w,h,samples=1152,648,8; bpy.ops.wm.read_factory_settings(use_empty=True); s=bpy.context.scene; global C; C=bpy.context
    s.render.engine='CYCLES'; c=s.cycles; c.device='CPU'; c.samples=samples; c.use_adaptive_sampling=True; c.adaptive_threshold=.1; c.use_denoising=True; c.denoiser='OPENIMAGEDENOISE'; c.max_bounces=3; c.diffuse_bounces=2; c.glossy_bounces=2; c.transmission_bounces=2; c.volume_bounces=0; c.caustics_reflective=c.caustics_refractive=False; c.sample_clamp_indirect=6
    s.render.resolution_x=w; s.render.resolution_y=h; s.render.fps=fps; s.render.use_persistent_data=True; s.view_settings.view_transform='AgX'; s.view_settings.look='AgX - Medium High Contrast'
    wd=bpy.data.worlds.new('w'); s.world=wd; wd.use_nodes=True; b=wd.node_tree.nodes['Background']; b.inputs[0].default_value=(*world,1); b.inputs[1].default_value=ws; return s
def cam(loc,look,lens=40,f=None,fs=2.8):
    d=bpy.data.cameras.new('c'); o=bpy.data.objects.new('c',d); C.scene.collection.objects.link(o); C.scene.camera=o; d.lens=lens; aim(o,loc,look)
    if f: d.dof.use_dof=True; d.dof.focus_distance=f; d.dof.aperture_fstop=fs
    return o
def aim(o,loc,look): o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler()
def area(loc,look,size,power,col=(1,1,1),sy=None):
    d=bpy.data.lights.new('a','AREA'); d.energy=power; d.size=size; d.color=col
    if sy: d.shape='RECTANGLE'; d.size_y=sy
    o=bpy.data.objects.new('a',d); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def spot(loc,look,power,ang=40,col=(1,1,1),r=.1,blend=.3):
    d=bpy.data.lights.new('s','SPOT'); d.energy=power; d.spot_size=math.radians(ang); d.spot_blend=blend; d.color=col; d.shadow_soft_size=r; o=bpy.data.objects.new('s',d); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(Vector(look)-Vector(loc)).to_track_quat('-Z','Y').to_euler(); return o
def box(loc,dim,m,bev=0):
    bpy.ops.mesh.primitive_cube_add(size=1,location=loc); o=C.object; o.scale=dim; bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(m)
    if bev: b=o.modifiers.new('b','BEVEL'); b.width=bev; b.segments=3
    return o
def cyl(a,b,r,m,n=32):
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_cylinder_add(radius=r,depth=(b-a).length,vertices=n,location=(a+b)/2); o=C.object; o.rotation_euler=(b-a).to_track_quat('Z','Y').to_euler(); o.data.materials.append(m); bpy.ops.object.shade_auto_smooth(); return o
def ez(x): x=max(0,min(1,x)); return x*x*(3-2*x)
def render(name,frames,upd=None,every=1):
    s=C.scene; ar=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []; still=[int(x) for x in ar if x.isdigit()]; d=f'{H}/out/{name}'; os.makedirs(d,exist_ok=True); s.render.image_settings.file_format='JPEG'; s.render.image_settings.quality=96
    every=int(os.environ.get('EV',every)); fa=int(os.environ.get('FA',1)); fb=int(os.environ.get('FB',frames))
    for f in range(fa,fb+1):
        s.frame_set(f); 
        if upd: upd(f,(f-1)/max(1,frames-1))
        if still:
            if f not in still: continue
            p=f'{H}/out/{name}_{f}.jpg'
        else:
            if (f-fa)%every: continue
            p=f'{d}/{(f-fa)//every:04d}.jpg'
            if os.path.exists(p): continue
        s.render.filepath=p; bpy.ops.render.render(write_still=True)

def crumple(n=6,seed=5):   # shirts dropped on a lump: natural crumpled shapes, cached to disk
    p=f'{H}/tex/crumple.npz'; o=shirt('white','plain',g=.034); base=o.data
    if not os.path.exists(p):
        r=random.Random(seed); out={}
        bpy.ops.mesh.primitive_plane_add(size=6,location=(0,0,0)); fl=collide(C.object,25); lumps=[]
        for k in range(n):
            q=o if k==0 else o.copy(); 
            if k: q.data=base.copy(); q.modifiers.clear(); C.scene.collection.objects.link(q)
            x=k*2.6; q.location=(x+r.uniform(-.1,.1),r.uniform(-.1,.1),.62); q.rotation_euler=(r.uniform(-1.3,1.3),r.uniform(-1.3,1.3),r.uniform(0,6.28)); q['x']=x
            bpy.ops.mesh.primitive_uv_sphere_add(radius=.2+.06*r.random(),location=(x,0,-.02)); collide(C.object,25); lumps.append(C.object); cloth(q,None,bend=.12,q=6,selfc=True)
        fl.scale=(6,1,1); C.scene.frame_end=60
        for f in range(1,56): C.scene.frame_set(f)
        dg=C.evaluated_depsgraph_get()
        for k,q in enumerate([z for z in C.scene.objects if 'cloth' in z.modifiers]):
            e=q.evaluated_get(dg); m=e.to_mesh(); w=np.array([e.matrix_world@v.co for v in m.vertices]); w[:,0]-=q['x']; out[str(k)]=w; e.to_mesh_clear()
        np.savez(p,**out)
        for z in list(C.scene.objects): bpy.data.objects.remove(z)
        C.scene.frame_set(1)
    else: bpy.data.objects.remove(o)
    Z=np.load(p); return base,[Z[k] for k in Z.files]
def crumples(cols):
    base,Z=crumple(); M={}
    for name,style in cols:
        L=[]
        for z in Z:
            me=base.copy(); me.vertices.foreach_set('co',z.ravel()); me.materials.clear(); [me.materials.append(m) for m in clothmats(name,style)]; me.update(); L.append(me)
        M[(name,style)]=L
    return M
def inst(me,loc,rot,sc=1,sub=0):
    o=bpy.data.objects.new('i',me); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; o.scale=(sc,)*3
    if sub: fin(o,1)
    return o
def heap(M,cols,cx,cy,rad,h,n,rnd,pw=1.25):   # scatter shirts over a noisy cone
    for k in range(n):
        a=rnd.uniform(0,6.283); r=rad*rnd.random()**.55; z=h*max(0,1-r/rad)**(1/pw)*(1+.12*math.sin(a*3+cx))
        o=inst(rnd.choice(M[rnd.choice(cols)]),(cx+r*math.cos(a),cy+r*math.sin(a),z-.12),(rnd.uniform(-.7,.7)+.5*math.sin(a),rnd.uniform(-.7,.7)-.5*math.cos(a),rnd.uniform(0,6.28)),rnd.uniform(.95,1.25))
def cone(cx,cy,rad,h,m):
    bpy.ops.mesh.primitive_cone_add(vertices=48,radius1=rad*.93,radius2=0,depth=h*.9,location=(cx,cy,h*.45-.1)); C.object.data.materials.append(m)
def capsule(a,b,r,m,r2=None):
    a,b=Vector(a),Vector(b); r2=r2 or r; L=[]
    for k in range(7):
        t=k/6; bpy.ops.mesh.primitive_uv_sphere_add(segments=20,ring_count=12,radius=r+(r2-r)*t,location=a+(b-a)*t); C.object.data.materials.append(m); bpy.ops.object.shade_smooth(); L.append(C.object)
    return L
def join(L):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=C.object; m=o.modifiers.new('r','REMESH'); m.mode='VOXEL'; m.voxel_size=.014; bpy.ops.object.modifier_apply(modifier='r'); s=o.modifiers.new('s','SMOOTH'); s.iterations=8; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.shade_smooth(); return o
def figure(top,skin,x=0,y=0):   # person sitting on the floor, facing +y; the head is always covered
    c=capsule; b=join(c((x-.12,y,.12),(x+.12,y,.12),.17,top)+c((x,y,.15),(x,y+.05,.52),.165,top,.17)+c((x-.19,y+.05,.56),(x+.19,y+.05,.56),.07,top)+c((x-.2,y+.05,.55),(x-.26,y+.12,.32),.055,top)+c((x+.2,y+.05,.55),(x+.26,y+.12,.32),.055,top)+c((x-.14,y+.05,.12),(x-.42,y+.36,.12),.11,top,.085)+c((x+.14,y+.05,.12),(x+.42,y+.36,.12),.11,top,.085)+c((x-.42,y+.36,.1),(x+.1,y+.5,.08),.08,top,.06)+c((x+.42,y+.36,.1),(x-.1,y+.5,.08),.08,top,.06)+c((x,y+.06,.58),(x,y+.08,.70),.06,top))
    arm=join(c((x-.26,y+.12,.32),(x-.1,y+.42,.34),.045,skin,.03)+c((x-.1,y+.42,.34),(x-.05,y+.5,.33),.034,skin,.024)); arm2=join(c((x+.26,y+.12,.32),(x+.1,y+.42,.34),.045,skin,.03)+c((x+.1,y+.42,.34),(x+.05,y+.5,.33),.034,skin,.024))
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20,radius=.115,location=(x,y+.1,.8)); hd=C.object; hd.scale=(.86,1,1.2); hd.data.materials.append(skin); bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); bpy.ops.object.shade_smooth()
    return [b,arm,arm2,hd]
def sheet(w,l,loc,m,g=.024,rot=(0,0,0)):
    nx,ny=int(w/g),int(l/g); V=[(i*g-w/2,j*g-l/2,0) for j in range(ny+1) for i in range(nx+1)]; F=[(j*(nx+1)+i,j*(nx+1)+i+1,(j+1)*(nx+1)+i+1,(j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]; me=bpy.data.meshes.new('sh'); me.from_pydata(V,[],F); u=me.uv_layers.new()
    for k in me.loops: u.data[k.index].uv=((V[k.vertex_index][0])/1.1,(V[k.vertex_index][1])/1.1)
    me.materials.append(m); me.polygons.foreach_set('use_smooth',[True]*len(F)); o=bpy.data.objects.new('sh',me); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=rot; return o
def lint(n,lo,hi,rnd,r=(.0012,.004),col=(.9,.86,.8),emit=.6):   # floating fibre dust: returns update(t seconds)
    m=mat('lint',col,1,emit=emit); L=[]
    bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=1,radius=1); me=C.object.data; bpy.data.objects.remove(C.object); me.materials.append(m)
    for k in range(n):
        o=bpy.data.objects.new('l',me); C.scene.collection.objects.link(o); p=[rnd.uniform(a,b) for a,b in zip(lo,hi)]; s=rnd.uniform(*r); o.scale=(s,s*rnd.uniform(1,4),s); o.rotation_euler=[rnd.uniform(0,6) for _ in range(3)]; L.append((o,p,rnd.uniform(0,6.28),rnd.uniform(.3,1)))
    def up(t):
        for o,p,h,v in L: o.location=(p[0]+.10*math.sin(t*v+h)+.06*t*v,p[1]+.08*math.cos(t*v*.8+h),p[2]+.07*math.sin(t*v*1.1+h*2)-.03*t*v)
    return up
def shaft(a,b,w0,w1,m):   # fake light beam: soft emissive ribbon
    a,b=Vector(a),Vector(b); bpy.ops.mesh.primitive_plane_add(size=1); o=C.object; me=o.data; side=Vector((1,0,0)); P=[a-side*w0/2,a+side*w0/2,b+side*w1/2,b-side*w1/2]
    for v,q in zip([me.vertices[i] for i in me.polygons[0].vertices],P): v.co=q
    for l,uv in zip(me.loops,((0,0),(1,0),(1,1),(0,1))): me.uv_layers[0].data[l.index].uv=uv
    me.materials.append(m); return o
def beammat(st=.35,col=(1,.82,.55)):
    m=bpy.data.materials.new('beam'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); t=n.new('ShaderNodeBsdfTransparent'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(*col,1); e.inputs[1].default_value=st
    uv=n.new('ShaderNodeTexCoord'); sp=n.new('ShaderNodeSeparateXYZ'); l.new(uv.outputs['UV'],sp.inputs[0]); s=n.new('ShaderNodeMath'); s.operation='MULTIPLY'; s.inputs[1].default_value=math.pi; l.new(sp.outputs[0],s.inputs[0]); q=n.new('ShaderNodeMath'); q.operation='SINE'; l.new(s.outputs[0],q.inputs[0]); q2=n.new('ShaderNodeMath'); q2.operation='POWER'; q2.inputs[1].default_value=2; l.new(q.outputs[0],q2.inputs[0]); i=n.new('ShaderNodeMath'); i.operation='SUBTRACT'; i.inputs[0].default_value=1; l.new(sp.outputs[1],i.inputs[1]); p=n.new('ShaderNodeMath'); p.operation='MULTIPLY'; l.new(q2.outputs[0],p.inputs[0]); l.new(i.outputs[0],p.inputs[1]); w=n.new('ShaderNodeMath'); w.operation='MULTIPLY'; w.inputs[1].default_value=.35; l.new(p.outputs[0],w.inputs[0]); l.new(w.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); return m
def neck(o,x,y,z=.665,r=.125,w=.055):   # draw the baked scarf in at the neck so head and shoulders read
    for v in o.data.vertices:
        p=v.co+o.location; d=Vector((p.x-x,p.y-y)); k=math.exp(-((p.z-z)/w)**2); R=d.length
        if R>r and k>.01 and R<.45: q=(R+(r+.12*(R-r)-R)*k)/R; v.co.x=x+d.x*q-o.location.x; v.co.y=y+d.y*q-o.location.y
def knot(x,y,m,z=.665,r=.135):
    bpy.ops.mesh.primitive_torus_add(major_radius=r,minor_radius=.026,location=(x,y,z),rotation=(.12,0,0),major_segments=64,minor_segments=14); o=C.object; o.scale=(1,1,1.5)
    for v in o.data.vertices: a=math.atan2(v.co.y,v.co.x); v.co*=1+.03*math.sin(a*17)+.02*math.sin(a*7+1); 
    o.data.materials.append(m); bpy.ops.object.shade_smooth()
    for q in(-1,1): t=join(capsule((x,y-r-.01,z),(x+q*.055,y-r-.05,z-.17),.026,m,.034))
