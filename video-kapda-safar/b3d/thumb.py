# thumbnail background: python thumb.py
import sys; sys.argv=['mount.py','--','0']
exec(compile(open('mount.py').read().replace("if __name__=='__main__': render","if 0: render"),'mount.py','exec'))
s=C.scene; s.render.resolution_x,s.render.resolution_y=1280,720; s.cycles.samples=40; s.cycles.max_bounces=5; s.frame_set(60); u(60,.55)
h=shirt('red','check'); 
for v in h.data.vertices: v.co.z+=.03*math.sin(v.co.x*9+2*math.sin(v.co.y*6))
h.location=(1.02,.55,1.30); h.rotation_euler=(1.35,.32,-.25); h.scale=(.95,)*3; fin(h,2)
area((1.6,-1.8,2.2),(1,.6,1.2),.8,60,(1,.93,.84)); aim(c,(-.25,-2.15,1.35),(.12,3.2,1.42)); c.data.lens=28; c.data.dof.focus_distance=3.6; c.data.dof.aperture_fstop=5.6
s.render.image_settings.file_format='PNG'; s.render.filepath=H+'/out/thumb_bg.png'; bpy.ops.render.render(write_still=True)
