# plan.json -> upload.txt (with real chapter times) and subtitles.srt
import json,shutil
P=json.load(open('plan.json')); M=P['marks']; f=lambda t:'%d:%02d'%(int(t)//60,int(t)%60)
ch=[('0:00','₹3,500 की घड़ी ₹500 में?')]+[(f(s['at']),s['v'][2]['t']) for s in P['shots'] if s['v'][1]=='chap']+[(f(P['st']['46']),'बदलता हुआ चोर बाज़ार'),(f(P['st']['49']),'जाने से पहले 4 बातें')]
open('upload.txt','w',encoding='utf8').write(open('upload_base.txt',encoding='utf8').read().replace('{CH}','\n'.join(' '.join(c) for c in ch)))
shutil.copy('cap.srt','subtitles.srt')
