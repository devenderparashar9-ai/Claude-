# 3D bales of used clothes (Blender/Cycles). blender-python bale.py <scene> [-- frame ...]
import sys,os; sys.path.insert(0,'/root/w/video-kapda-safar/b3d')
import lib; from lib import *
import bpy,math,random,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
lib.H=H='/root/w/b3'; os.makedirs(H+'/tex',exist_ok=True); os.makedirs(H+'/out',exist_ok=True)
PAL.update({'blue':((38,52,84),(150,160,176)),'navy':((20,26,44),(120,128,150)),'grey':((84,84,86),(168,168,170)),'white':((204,198,186),(170,172,178)),'mustard':((168,118,44),(224,204,160)),'orange':((158,74,38),(220,190,160)),'purple':((66,44,78),(180,165,190)),'pink':((168,98,108),(226,200,200)),'teal':((36,86,92),(180,206,206)),'black':((24,24,27),(70,70,76)),'beige':((156,136,108),(214,200,176)),'denim':((66,88,124),(150,168,196))})
COL=[('navy','plain'),('denim','plain'),('beige','plain'),('blue','stripe'),('black','plain'),('grey','plain'),('red','check'),('mustard','plain'),('teal','plain'),('green','check'),('white','plain'),('pink','plain'),('grey','stripe'),('purple','plain'),('blue','check'),('orange','plain'),('black','plain'),('grey','plain')]
def setup(samples=10,w=1280,h=720,**k):
    s=reset(**k); s.render.resolution_x=w; s.render.resolution_y=h; s.cycles.samples=6; s.cycles.adaptive_threshold=.06; return s
def mats():
    L=[]
    for n,(c,st) in enumerate(COL):
        k=f'b{n}'; L.append(bpy.data.materials.get(k) or mat(k,img=tex(c,st),rough=.95,bump=.45,scale=260,sheen=.25))
    return L
def noise1(r,n,oct=4):   # periodic smooth noise
    t=np.linspace(0,2*np.pi,n,endpoint=False); y=np.zeros(n)
    for o in range(1,oct*3): y+=r.normal(0,1)/o**.8*np.sin(o*t+r.uniform(0,6.28))
    return y/3
class Bale:
    def __init__(s,seed=1,L=.98,W=.62,HH=.56,layers=40,wires=(-.34,-.115,.115,.34),loose=0,npu=300,label=None):
        r=np.random.default_rng(seed); s.__dict__.update(L=L,W=W,HH=HH,wires=wires); V=[];F=[];M=[];UV=[]
        per=2*(L+W); u=np.arange(npu)/npu*per; z=0; hs=r.uniform(.45,1.6,layers); hs=hs/hs.sum()*HH
        def rect(u):
            a=u%per; P=np.zeros((len(a),2)); N=np.zeros((len(a),2)); 
            for k,(lo,ln,p0,d,nn) in enumerate([(0,L,(-L/2,-W/2),(1,0),(0,-1)),(L,W,(L/2,-W/2),(0,1),(1,0)),(L+W,L,(L/2,W/2),(-1,0),(0,1)),(2*L+W,W,(-L/2,W/2),(0,-1),(-1,0))]):
                m=(a>=lo)&(a<lo+ln); t=(a[m]-lo)[:,None]; P[m]=np.array(p0)+t*np.array(d); N[m]=nn
            return P,N
        P,N=rect(u); rr=.07   # round the corners
        q=np.maximum(0,np.abs(P)-np.array([L/2-rr,W/2-rr])); ql=np.linalg.norm(q,axis=1); k=(q>0).all(1); sg=np.sign(P); P[k]=(sg*(np.array([L/2-rr,W/2-rr])+q/np.maximum(ql,1e-6)[:,None]*rr))[k]; N=np.where((ql>1e-3)[:,None],sg*q/np.maximum(ql,1e-6)[:,None]*.5+N*.5,N)
        nv=7; ph=np.linspace(-np.pi/2,np.pi/2,nv)
        for j in range(layers):
            h=hs[j]; base=noise1(r,npu)*.015+r.normal(0,.008); wob=noise1(r,npu,5)*.011; th=np.clip(.75+.55*noise1(r,npu,5),.15,1.7); wr=noise1(r,npu,26)*.006; cuts=np.sort(r.integers(0,npu,r.integers(5,11))); seg=np.searchsorted(cuts,np.arange(npu))%len(cuts); cm=r.integers(0,len(COL),len(cuts)); so=r.normal(0,.010,len(cuts)); off=so[seg]; off=np.convolve(np.r_[off[-3:],off,off[:3]],np.ones(7)/7,'valid'); i0=len(V); uvo=r.uniform(0,1,(len(cuts),2))
            fold=1+.25*np.sin(u*r.uniform(20,60)+r.uniform(0,6))*r.uniform(0,1)
            for v in range(nv):
                out=base+off+wr*np.cos(ph[v])+np.cos(ph[v])*min(h*1.3,.030)*fold*th; zz=z+h/2+np.sin(ph[v])*h*.72*th+wob+wr*.5+.016*np.sin(P[:,0]*5.1+1.3+z*3)*np.cos(P[:,1]*6+.5)+.010*np.sin(P[:,0]*13+z*17+P[:,1]*4)
                for a in range(npu): V.append((P[a,0]+N[a,0]*out[a]-N[a,0]*.012,P[a,1]+N[a,1]*out[a]-N[a,1]*.012,zz[a])); UV.append((uvo[seg[a]][0]+u[a]*.9,uvo[seg[a]][1]+(v/nv)*h*1.2))
            for v in range(nv-1):
                for a in range(npu): b=(a+1)%npu; F.append((i0+v*npu+a,i0+v*npu+b,i0+(v+1)*npu+b,i0+(v+1)*npu+a)); M.append(cm[seg[a]])
            z+=h
        nx,ny=110,70; X=np.linspace(-L/2+.004,L/2-.004,nx); Y=np.linspace(-W/2+.004,W/2-.004,ny)   # top and bottom: flattened garments
        for top in(1,0):
            i0=len(V); c=r.uniform(-.5,.5,(9,2))*[L,W]; cc=r.integers(0,len(COL),9); hh=r.uniform(-.008,.010,9); w1=[(r.uniform(8,34),r.uniform(8,34),r.uniform(0,6),r.uniform(.001,.0035)) for _ in range(9)]
            G=np.array([(x,y) for y in Y for x in X]); dd=np.linalg.norm((G[:,None]-c[None])*[1,1.3],axis=2)+.03*np.sin(G[:,:1]*23+c[None,:,0]*9); own=dd.argmin(1); zz=hh[own]+sum(a*np.sin(f*G[:,0]+g*G[:,1]+p+own) for f,g,p,a in w1); ed=np.minimum(L/2-np.abs(G[:,0]),W/2-np.abs(G[:,1])); zz-=.03*np.exp(-ed/.02)
            for (x,y),q in zip(G,zz): V.append((x,y,HH+.006+q if top else -.004)); UV.append((x*.9,y*.9))
            for b in range(ny-1):
                for a in range(nx-1): f=(i0+b*nx+a,i0+b*nx+a+1,i0+(b+1)*nx+a+1,i0+(b+1)*nx+a); F.append(f if top else f[::-1]); M.append(cc[own[b*nx+a]])
        s.V0=np.array(V); me=bpy.data.meshes.new('bale'); me.from_pydata(s.V0.tolist(),[],F); [me.materials.append(m) for m in mats()]; me.polygons.foreach_set('material_index',M); me.polygons.foreach_set('use_smooth',[True]*len(F)); uv=me.uv_layers.new(); li=np.zeros(len(me.loops),int); me.loops.foreach_get('vertex_index',li); uv.data.foreach_set('uv',np.array(UV)[li].ravel()); s.me=me; s.o=bpy.data.objects.new('bale',me); C.scene.collection.objects.link(s.o); s.W_=[]
        s.pose(loose)
    def warp(s,V,loose=0,pinch=1,dent=0):
        V=V.copy(); g=sum(np.exp(-((V[:,0]-x)/.030)**2) for x in s.wires); b=pinch*(1-.35*loose); f=.030*(1-g*2.3)*b   # bulge between the wires, bite under them
        cy=V[:,1]/(s.W/2); cz=(V[:,2]-s.HH/2)/(s.HH/2); V[:,1]+=np.sign(cy)*np.minimum(1,np.abs(cy))**3*f; n3=.014*np.sin(V[:,0]*9+V[:,2]*11)+.010*np.sin(V[:,0]*21-V[:,2]*17+1)+.006*np.sin(V[:,0]*47+V[:,2]*39); V[:,1]+=np.sign(cy)*np.minimum(1,np.abs(cy))**3*n3; V[:,2]+=np.sign(cz)*np.abs(np.clip(cz,-1,1))**3*f
        if loose: V[:,2]*=1+.10*loose; V[:,1]+=.018*loose*np.sin(V[:,2]*31+V[:,0]*9)
        if dent: d=np.exp(-((V[:,0]-.0)/.17)**2-((V[:,1]+.02)/.15)**2); V[:,2]-=dent*d*np.clip(V[:,2]/s.HH,0,1)**2
        return V
    def pose(s,loose=0,pinch=1,dent=0): s.me.vertices.foreach_set('co',s.warp(s.V0,loose,pinch,dent).ravel()); s.me.update()
    def wire(s,loose=0,m=None,bow=None,pairs=(-.006,.006)):   # iron wire round each waist; bow = list of outward gaps in metres
        m=m or bpy.data.materials.get('wire') or mat('wire',(.62,.60,.57),.32,1); out=[]
        for n,x in enumerate(s.wires):
            for d in pairs:
                pts=[]; w,h=s.W/2,s.HH; rr=.05; gap=(bow or [0]*9)[n]
                for t in np.linspace(0,1,120,endpoint=False):
                    a=t*2*np.pi; cx,cz=np.cos(a),np.sin(a); e=.16; py=np.sign(cx)*abs(cx)**e*w; pz=h/2+np.sign(cz)*abs(cz)**e*h/2; p=s.warp(np.array([[x,py,pz]]),loose)[0]; nrm=np.array([0,py/w,(pz-h/2)/(h/2)]); nrm/=np.linalg.norm(nrm)+1e-6; q=p+nrm*.020
                    if gap: q[1]-=gap*max(0,-cx)**3*(1+.1*np.sin(a*5)); q[2]+=gap*.5*max(0,cz)**3
                    pts.append((x+d+.003*np.sin(a*3+n),q[1],q[2]))
                cu=bpy.data.curves.new('w','CURVE'); cu.dimensions='3D'; cu.bevel_depth=.0032; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); sp.points.add(len(pts)-1); [setattr(sp.points[i],'co',(*p,1)) for i,p in enumerate(pts)]; sp.use_cyclic_u=True; cu.materials.append(m); o=bpy.data.objects.new('w',cu); o.parent=s.o; C.scene.collection.objects.link(o); out.append((o,np.array(pts)))
        s.W_=out; return out
FN='/root/w/fonts/Mukta-ExtraBold.ttf'
def label(txts,name,w=520,h=300,bg=(238,232,214),fg=(28,26,24),fs=90):
    p=f'{H}/tex/{name}.png'; im=Image.new('RGB',(w,h),bg); d=ImageDraw.Draw(im); y=(h-len(txts)*fs*1.1)/2
    for t in txts: f=ImageFont.truetype(FN,fs); d.text((w/2,y+fs*.55),t,font=f,fill=fg,anchor='mm'); y+=fs*1.1
    a=np.array(im,float)+np.random.default_rng(1).normal(0,5,(h,w,1)); im=Image.fromarray(np.clip(a,0,255).astype('uint8')).filter(ImageFilter.GaussianBlur(.6)); im.save(p); return p
def card(p,loc,rot,w,h,bend=.02,rough=.7,par=None):
    o=sheet(w,h,loc,mat('card',img=p,rough=rough),g=w/16); u=o.data.uv_layers[0]; 
    for l in o.data.loops: v=o.data.vertices[l.vertex_index].co; u.data[l.index].uv=(v.x/w+.5,v.y/h+.5)
    for v in o.data.vertices: v.co.z+=bend*math.cos(v.co.x/w*3)*.5
    o.rotation_euler=rot; o.parent=par; return o
def godown(light=1):
    conc=mat('conc',(.30,.28,.25),.85,bump=.5,scale=5); wall=mat('wall',(.42,.38,.32),.95,bump=.6,scale=3); iron=mat('iron',(.16,.16,.17),.5,.7)
    box((0,4,-.02),(40,40,.02),conc); return conc,wall,iron
def noshell(k): return k
PC=lambda: setattr(C.scene.render,'resolution_percentage',int(os.environ.get('PC',100)))
def clone(src,loc,rz,sc=1):
    o=src.o.copy(); C.scene.collection.objects.link(o); o.location=loc; o.rotation_euler=(0,0,rz); o.scale=(sc,)*3
    for w,_ in src.W_: q=w.copy(); q.parent=o; C.scene.collection.objects.link(q)
    return o
def protos(n,seed=20):
    B=[Bale(seed+i) for i in range(n)]
    for x in B: x.wire(); x.o.location=(0,-60,0)
    return B
def caps(a,b,r,m,r2=None,n=9):
    a,b=Vector(a),Vector(b); r2=r2 or r; L=[]
    for k in range(n):
        t=k/(n-1); bpy.ops.mesh.primitive_uv_sphere_add(segments=18,ring_count=12,radius=r+(r2-r)*t,location=a+(b-a)*t); L.append(C.object)
    return L
def hand(fist=False):   # cotton work glove and sleeve; fingertip at the origin, pointing +x
    m=mat('glove',(.80,.76,.66),.95,bump=.9,scale=420,sheen=.5); k=mat('cuff',(.16,.22,.34),.95,bump=.6,scale=300,sheen=.3); c=caps; L=[]
    if not fist: L+=c((-.008,0,0),(-.034,0,.003),.0098,m,.0105)+c((-.034,0,.003),(-.088,0,0),.0105,m,.0125)
    else: L+=c((-.050,0,-.030),(-.050,0,.0),.0115,m)+c((-.050,0,0),(-.088,0,.004),.0115,m,.0125)
    for j,y in enumerate((-.021,-.041,-.060)): r=.0112-.0006*j; L+=c((-.088,y,-.002),(-.048,y,.002),r+.001,m,r)+c((-.048,y,.002),(-.046,y,-.028),r,m)+c((-.046,y,-.028),(-.078,y,-.032),r,m)
    L+=c((-.140,.012,-.014),(-.096,.026,-.022),.0135,m,.012)+c((-.096,.026,-.022),(-.060,.012,-.032),.012,m,.0105)
    for y in(0,-.021,-.041,-.059): L+=c((-.086,y,-.001+.004*(1-abs(y+.03)/.03)),(-.160,y*.62-.010,-.006),.0128,m,.0185)
    L+=c((-.165,-.028,-.006),(-.215,-.028,-.006),.030,m,.029)
    def jn(L,v,it):
        bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in L]; C.view_layer.objects.active=L[0]; bpy.ops.object.join(); o=C.object; q=o.modifiers.new('r','REMESH'); q.mode='VOXEL'; q.voxel_size=v; bpy.ops.object.modifier_apply(modifier='r'); s=o.modifiers.new('s','SMOOTH'); s.iterations=it; bpy.ops.object.modifier_apply(modifier='s'); bpy.ops.object.shade_smooth(); return o
    g=jn(L,.0022,5); g.data.materials.clear(); g.data.materials.append(m)
    # fist in the tall frame gets a longer sleeve
    Z=bool(os.environ.get('VERT')) and fist; s=jn(c((-.205,-.028,-.006),(-.50-.9*Z,-.028,-.006),.040,k,.055+.02*Z,16+44*Z),.004+.003*Z,3); s.data.materials.clear(); s.data.materials.append(k); s.data.polygons.foreach_set('material_index',[0]*len(s.data.polygons))
    for v in s.data.vertices: q=.0016*math.sin(v.co.x*170+v.co.z*55+2*math.sin(v.co.x*31))+.0012*math.sin(v.co.x*260-v.co.y*80); v.co.y+=q*1.2; v.co.z+=q
    e=bpy.data.objects.new('hand',None); C.scene.collection.objects.link(e); g.parent=s.parent=e; return e
if os.environ.get('VERT'):   # 9:16 version for the reel: same scenes, portrait frame, wider lens; frames go to out/v_NAME
    _s,_c,_r=setup,cam,render
    def setup(samples=10,w=1280,h=720,**k): s=_s(samples,w,h,**k); s.render.resolution_x,s.render.resolution_y=720,1280; return s
    def cam(loc,look,lens=40,f=None,fs=2.8): return _c(loc,look,lens*float(os.environ.get('LENS','.8')),f,fs)
    def render(name,frames,upd=None,every=1): _r('v_'+name,frames,upd,every)
