import json,pandas as pd,story
P=json.load(open('plan.json')); import sys; D=sys.argv[1].rstrip('/')+'/'
from parse2 import segs
S={s['i']:s for s in segs()}
ids=[str(s['v'][1]) for s in P['shots'] if s['v'][0]=='c']; df=pd.read_parquet('../pex/p.parquet',columns=['title','video']); 
T={}
for t,v in zip(df.title,df.video):
    for part in v.replace('?','/').split('/'):
        p=part.split('-')[0].split('.')[0]
        if p in ids and p not in T: T[p]=t.split('·')[0].strip()
f=lambda x:'%d:%05.2f'%(x//60,x%60); first=min(v for v in P['marks'].values())
CH={'INTRO':'Introduction','CH1':'Chapter 1','CH2':'Chapter 2','CH3':'Chapter 3','CH4':'Chapter 4','CH5':'Chapter 5','CH6':'Chapter 6','CH7':'Chapter 7','END':'Conclusion'}
MO={'INTRO':'Suspense track, ducked under the voice','CH1':'Room tone and taps','CH2':'Natural clip sound','CH3':'Natural clip sound','CH4':'Room tone','CH5':'Low tension track until the bad-debt maths ends','CH6':'Room tone and taps','CH7':'Minimal corporate track until the figures begin','END':'Warm closing track'}
o=['# Scene timeline','',f"Length {f(P['total'])}, 25 fps, 1920×1080, {len(P['shots'])} shots.",'','Footage numbers are Pexels video IDs. The full list is in `Media_Attribution.md`.','']
last=None
for s in P['shots']:
    c=S[s['seg']]['ch'] if isinstance(s['seg'],int) else last
    if c!=last and isinstance(s['seg'],int): o+=['',f'## {CH[c]}','',f'Sound: {MO[c]}.','','| Start | Seconds | Picture |','|---|---|---|']; last=c
    v=s['v']; o.append(f"| {f(s['at'])} | {s['dur']:.2f} | "+(f"Footage {v[1]}: {T.get(str(v[1]),'')}" if v[0]=='c' else {'title':'Title card','end':'End card','chap':'Chapter card: '+str(s.get('P',{}).get('t',''))}.get(v[1],f'Motion graphic `{v[1]}`'))+' |')
open(D+'Scene_Timeline.md','w').write('\n'.join(o)+'\n')
u=sorted(set(ids),key=int)
a=['# Media attribution','','## Footage','',f'All {len(u)} clips come from Pexels under the [Pexels License](https://www.pexels.com/license/), which allows free commercial use and does not require credit. They are listed here for your records.','','**All footage is illustrative.** None of it was filmed at Metro India, Reliance Retail, D-Mart or Udaan. Shots in those sections carry an on-screen "सांकेतिक दृश्य" label. Many warehouse, van and supermarket clips were filmed outside India.','','| ID | Description | Link |','|---|---|---|']
a+=[f"| {i} | {T.get(i,'')} | https://www.pexels.com/video/{i}/ |" for i in u]
a+=['','## Narration','','Synthetic Hindi voice made with VoxCPM2 (Apache-2.0). The voice was designed from a text description. It is not a recording of a person and does not copy anyone\'s voice.','','YouTube may ask you to disclose realistic synthetic media. Check its current rules when you upload.','','## Music and sound effects','','All music, chapter stings, effects and room tone were synthesised for this film by `music.py` in the project files. No third-party music was used. Some street, factory and store shots keep the quiet natural sound of their own Pexels clip.','','## Graphics and font','','The motion graphics are original. The typeface is [Mukta](https://fonts.google.com/specimen/Mukta), under the SIL Open Font License.']
open(D+'Media_Attribution.md','w').write('\n'.join(a)+'\n'); print(len(u),[i for i in u if not T.get(i)])
