# plan.json -> upload.txt (with real chapter times) and subtitles.srt
import json,shutil
P=json.load(open('plan.json')); f=lambda t:'%d:%02d'%(int(t)//60,int(t)%60)
ch=[('0:00','रात 10 बजे: ₹9,200 का गल्ला')]+[(f(s['at']),((s['v'][2]['l']+': ' if 'बजे' in s['v'][2]['l'] else '')+s['v'][2]['t'])) for s in P['shots'] if s['seg']=='chap']+[(f(P['st']['52']),'धंधा शुरू करने से पहले 3 बातें')]
t=open('upload_base.txt',encoding='utf8').read().replace('{CH}','\n'.join(' '.join(c) for c in ch)); open('upload.txt','w',encoding='utf8').write(t); shutil.copy('cap.srt','subtitles.srt')
print(t.split('CHAPTERS')[1].split('SOURCES')[0]); print('title chars',[len(x) for x in t.split('\n')[1:6] if x],'tags chars',len(t.split('TAGS\n')[1]))
