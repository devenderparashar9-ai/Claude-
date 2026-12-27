import json,os,subprocess
from shot import name,P
L=[name(j,s) for j,s in enumerate(P['shots'])]; miss=[l for l in L if not os.path.exists(l)]; print('missing',miss)
bad=0;tot=0
for l,s in zip(L,P['shots']):
    n=int(subprocess.check_output(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=nb_frames','-of','csv=p=0',l],text=True).strip().strip(',')); tot+=n
    if n!=round(s['dur']*25): bad+=1; print('FRAMES',l,s['seg'],n,round(s['dur']*25))
print('frames',tot,'expected',round(P['total']*25),'bad',bad); open('list.txt','w').write(''.join(f"file '{l}'\n" for l in L))
