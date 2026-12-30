# routes of old clothes: python globe.py 1|2 ; also writes label positions
from lib import *; import json
from bpy_extras.object_utils import world_to_camera_view as w2c
part=int(sys.argv[1]) if sys.argv[1] in '12' else 1; s=reset(samples=14,world=(0,0,0),ws=1)
def P(lat,lon,r=1): a,b=math.radians(lat),math.radians(lon); return Vector((r*math.cos(a)*math.cos(b),r*math.cos(a)*math.sin(b),r*math.sin(a)))
bpy.ops.mesh.primitive_uv_sphere_add(segments=256,ring_count=128,radius=1); g=C.object; g.rotation_euler=(0,0,-math.pi/2); bpy.ops.object.shade_smooth()
m=bpy.data.materials.new('e'); m.use_nodes=True; n=m.node_tree.nodes; l=m.node_tree.links; b=n['Principled BSDF']; tc=n.new('ShaderNodeTexCoord'); g.data.materials.append(m)
def T(f,nc=False): t=n.new('ShaderNodeTexImage'); t.image=bpy.data.images.load(f'{H}/tex/{f}'); t.projection='SPHERE'; t.interpolation='Cubic'; l.new(tc.outputs['Generated'],t.inputs[0]); t.image.colorspace_settings.name='Non-Color' if nc else 'sRGB'; return t
map_=T('earth-blue-marble.jpg'); hs=n.new('ShaderNodeHueSaturation'); hs.inputs['Value'].default_value=1.5; hs.inputs['Saturation'].default_value=1.05; l.new(map_.outputs[0],hs.inputs['Color']); l.new(hs.outputs[0],b.inputs['Base Color']); wt=T('earth-water.png',1); r=n.new('ShaderNodeMapRange'); r.inputs[3].default_value=.85; r.inputs[4].default_value=.55; l.new(wt.outputs[0],r.inputs[0]); l.new(r.outputs[0],b.inputs['Roughness']); bt=T('earth-topology.png',1); bp=n.new('ShaderNodeBump'); bp.inputs['Strength'].default_value=.7; bp.inputs['Distance'].default_value=.012; l.new(bt.outputs[0],bp.inputs['Height']); l.new(bp.outputs[0],b.inputs['Normal']); nt=T('earth-night.jpg'); l.new(nt.outputs[0],b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=.35
# atmosphere shell
bpy.ops.mesh.primitive_uv_sphere_add(segments=128,ring_count=64,radius=1.025); a=C.object; bpy.ops.object.shade_smooth(); q=bpy.data.materials.new('atm'); q.use_nodes=True; n=q.node_tree.nodes; l=q.node_tree.links; n.clear(); o=n.new('ShaderNodeOutputMaterial'); mx=n.new('ShaderNodeMixShader'); t=n.new('ShaderNodeBsdfTransparent'); e=n.new('ShaderNodeEmission'); e.inputs[0].default_value=(.25,.55,1,1); e.inputs[1].default_value=1.1; lw=n.new('ShaderNodeLayerWeight'); lw.inputs[0].default_value=.25; cr=n.new('ShaderNodeValToRGB'); cr.color_ramp.elements[0].position=.25; cr.color_ramp.elements[0].color=(0,0,0,1); cr.color_ramp.elements[1].position=.8; cr.color_ramp.elements[1].color=(.55,.55,.55,1); x=cr.color_ramp.elements.new(.97); x.color=(0,0,0,1); l.new(lw.outputs['Facing'],cr.inputs[0]); l.new(cr.outputs[0],mx.inputs[0]); l.new(t.outputs[0],mx.inputs[1]); l.new(e.outputs[0],mx.inputs[2]); l.new(mx.outputs[0],o.inputs[0]); a.data.materials.append(q)
sun=bpy.data.lights.new('sun','SUN'); sun.energy=4.2; sun.angle=.02; so=bpy.data.objects.new('sun',sun); C.scene.collection.objects.link(so)
KT=(22.9,70.0); PN=(29.39,76.97); hot=mat('hot',(1,.07,.015),1,emit=2.6); gold=mat('gold',(1,.42,.04),1,emit=3)
def arc(a,b,lift,w,mt):
    A,B=P(*a),P(*b); th=A.angle(B); cu=bpy.data.curves.new('a','CURVE'); cu.dimensions='3D'; cu.bevel_depth=w; cu.bevel_resolution=3; sp=cu.splines.new('POLY'); N=90; sp.points.add(N)
    for k in range(N+1): t=k/N; v=(A*math.sin((1-t)*th)+B*math.sin(t*th))/math.sin(th); sp.points[k].co=(*(v.normalized()*(1.004+lift*math.sin(math.pi*t))),1)
    cu.materials.append(mt); o=bpy.data.objects.new('a',cu); C.scene.collection.objects.link(o); cu.bevel_factor_end=0; return cu
def pin(a,rad,mt): bpy.ops.mesh.primitive_uv_sphere_add(segments=16,ring_count=8,radius=rad,location=P(*a,1.004)); o=C.object; o.data.materials.append(mt); return o
c=cam((3,0,0),(0,0,0),50); c.data.clip_start=.01; J={}
if part==1:
    SRC=[('अमेरिका',(38,-90),0.0),('कनाडा',(50,-97),.45),('यूरोप',(50,9),.9),('जापान',(36,138),1.6),('कोरिया',(37,127.5),2.0)]; AR=[(arc(p,KT,.10+.16*P(*p).angle(P(*KT))/2,.0032,hot),t0) for _,p,t0 in SRC]; PI=[pin(p,.012,hot) for _,p,_ in SRC]; pin(KT,.016,gold); N=140
    def u(f,t):
        e=ez(t); lon=-70+158*e; lat=36-6*t; d=3.7-.15*math.sin(math.pi*t); c.location=P(lat,lon,d); c.rotation_euler=(-c.location).to_track_quat('-Z','Y').to_euler(); so.rotation_euler=(-P(18,lon-28,5)).to_track_quat('-Z','Y').to_euler(); T=(f-1)/25
        for cu,t0 in AR: cu.bevel_factor_end=ez((T-.2-t0)/2.6)
        C.view_layer.update(); J[f]=[(nm,*[round(z,4) for z in w2c(C.scene,c,P(*p,1.02))[:2]],int(P(*p).dot(c.location.normalized())>.38)) for nm,p,_ in SRC]
else:
    ra=arc((14,60),KT,.0,.0026,hot); rb=arc(KT,PN,.03,.0032,gold); pk=pin(KT,.010,hot); pp=pin(PN,.012,gold); N=140
    def u(f,t):
        T=(f-1)/25; e=ez(t*1.25); d=2.6-.92*e; c.location=P(19+3*e,66+8*e,d); tg=P(26,73.5,1)*(.95*e); c.rotation_euler=(tg-c.location).to_track_quat('-Z','Y').to_euler(); so.rotation_euler=(-P(20,40,5)).to_track_quat('-Z','Y').to_euler(); ra.bevel_factor_end=ez(T/1.4); rb.bevel_factor_end=ez((T-1.7)/1.8); k=1+.35*max(0,math.sin((T-3.3)*5)) if T>3.3 else .01; pp.scale=(k,)*3
        C.view_layer.update(); J[f]=[(nm,*[round(z,4) for z in w2c(C.scene,c,P(*p,1.01))[:2]],int(T>t0)) for nm,p,t0 in(('गुजरात',KT,1.2),('पानीपत',PN,3.3))]
render(f'globe{part}',N,u,every=2)
if '--' not in sys.argv: json.dump(J,open(f'{H}/out/globe{part}.json','w'))
