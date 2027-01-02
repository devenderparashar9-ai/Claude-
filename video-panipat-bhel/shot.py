# renders footage shots: python shot.py [k n]  (worker k of n)
import json,subprocess,sys,os,hashlib
CL=os.environ.get('CLIPS','clips'); P=json.load(open('plan.json'));k,n=(int(sys.argv[1]),int(sys.argv[2])) if len(sys.argv)>2 else (0,1); os.makedirs('sh',exist_ok=True)
ENC='-an -c:v libx264 -preset veryfast -crf 12 -g 50 -pix_fmt yuv420p -color_primaries bt709 -color_trc bt709 -colorspace bt709 -color_range tv -video_track_timescale 12800'.split()
def probe(i):
    o=subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=r_frame_rate:format=duration','-of','csv=p=0',f'{CL}/{i}.mp4'],text=True).split(); a,b=o[0].strip(',').split('/'); return float(a)/float(b),float(o[1])
def name(j,s): return f"sh/{j:03d}_"+hashlib.md5(json.dumps([s['v'],s.get('P'),s['dur'],'v3']).encode()).hexdigest()[:8]+'.mp4'
if __name__=='__main__':
  for j,s in enumerate(P['shots']):
    if s['v'][0]!='c' or j%n!=k: continue
    o=name(j,s)
    if os.path.exists(o) or not os.path.exists(f'{CL}/{s["v"][1]}.mp4'): continue
    _,i,at=s['v'][:3]; f,d=probe(i); N=round(s['dur']*25); step=2 if f>40 else 1; sp=25*step/f   # source seconds->output: conform frame for frame
    need=N/25*sp**-1*1.0 if False else N*step/f
    if need>d-.1: slow=min(1.6,need/(d-.1)); at=0
    else: slow=1; at=max(0,min(at,d-need-.1))
    base='eq=contrast=1.05:saturation=1.04:gamma=%s,colorbalance=rs=-.012:bs=.02:rh=.02:bh=-.025,vignette=PI/7'%('1.12' if i in('36899602','20031164','a316033062') else '1.02')
    if i.split('_')[0] in('hero','khuli','taar','grade','press','mac','godown'): base=base.replace('contrast=1.05:saturation=1.04','contrast=1.14:saturation=1.14')
    vf=(f"select='not(mod(n,{step}))'," if step>1 else '')+f"setpts=N/25/TB*{slow:.4f},fps=25,scale=1920:1080:force_original_aspect_ratio=increase:flags=lanczos,crop=1920:1080,setsar=1,{base},format=yuv420p"
    r=subprocess.run(['nice','ffmpeg','-v','error','-y','-ss',f'{at:.3f}','-i',f'{CL}/{i}.mp4','-vf',vf,'-frames:v',str(N),*ENC,'-threads','2','-f','mp4',o+'.t'],capture_output=True,text=True)
    if r.returncode: print('ERR',i,r.stderr[-300:]); continue
    os.rename(o+'.t',o); print(j,i,N,'slow%.2f'%slow if slow>1 else '',flush=True)
