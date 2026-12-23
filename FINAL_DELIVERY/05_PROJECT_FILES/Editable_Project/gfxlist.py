import json; from shot import name,P
json.dump([dict(name=s['v'][1],P=s['P'],N=round(s['dur']*25),out=name(j,s)) for j,s in enumerate(P['shots']) if s['v'][0]=='g'],open('gfxlist.json','w'),ensure_ascii=False)
