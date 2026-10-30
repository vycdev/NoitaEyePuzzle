#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,math,time,collections
from report714 import validate,ROLES,qnearest
from bootstrap714 import bootstrap
from independent714 import independent
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';t=time.monotonic();rows=[json.loads(x) for x in (G/'sufficient.jsonl').open()];assert len(rows)==15360
validate(rows,{'644':4096,'662':1024})
for x in rows:
 assert x['X']==x['T']-x['D'] and x['C']==x['within']+x['cross'] and x['within']==sum(b['C'] for b in x['per']) and x['T']==sum(b['T'] for b in x['per'])
tables={}
for c,roles in ROLES.items():
 for role in roles:
  for lang in ('all','en','fi'):
   for scope in ('all','corner'):
    subset=[r for r in rows if r['cohort']==c and r['role']==role and (lang=='all' or r['language']==lang) and (scope=='all' or r['corner'])];values={'n':len(subset),'allocated':len([r for r in rows if r['cohort']==c and r['role']==role and (lang=='all' or r['language']==lang)]),'missing':0}
    for stat in ('T','D','C','X','within','cross','repeated','maximum','diagonal'):
     seq=sorted(r[stat] for r in subset);values[stat]={'sum':sum(seq),'q025':qnearest(seq,.025),'median':qnearest(seq,.5),'q975':qnearest(seq,.975)}
    tables['/'.join((c,role,lang,scope))]=values
# The zero probe is an inert fixture; target ranks are computed only after reference seal.
probe={'D':0,'C':0};one=bootstrap(rows,probe);two=independent(rows,probe);assert one==two
for key,draws in one.items():
 info={}
 for i,stat in ((1,'D'),(2,'C')):
  low=sorted(d[i][0] for d in draws if d[i][0] is not None);high=sorted(d[i][1] for d in draws if d[i][1] is not None)
  info[stat]={'lower_band_draw_95':[qnearest(low,.025),qnearest(low,.975)],'upper_band_draw_95':[qnearest(high,.025),qnearest(high,.975)],'undefined_draws':sum(d[i][0] is None for d in draws)}
 tables[key]['bootstrap_band_uncertainty']=info
(G/'reference_draws.json').write_text(json.dumps(one,separators=(',',':')))
(P/'REFERENCE_TABLES.json').write_text(json.dumps(tables,indent=2,sort_keys=True)+'\n')
print(json.dumps({'status':'PASS','rows':len(rows),'draws':2000,'tables':len(tables),'independent_all_draws_equal':True,'seconds':time.monotonic()-t,'placeholder_probe':'zero only; no target data'},indent=2))
