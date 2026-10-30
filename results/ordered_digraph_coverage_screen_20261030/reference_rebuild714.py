#!/Users/vycdev/eyeloop/venv/bin/python
import json,pathlib,collections,math
P=pathlib.Path(__file__).resolve().parent;G=P/'generated';rows=[json.loads(x) for x in (G/'sufficient.jsonl').open()];draws=json.loads((G/'reference_draws.json').read_text());expected=json.loads((P/'REFERENCE_TABLES.json').read_text());out={}
def nearest(values,p):
 if not values:return None
 counts=collections.Counter(values);at=math.ceil(len(values)*p);n=0
 for value in sorted(counts):
  n+=counts[value]
  if n>=at:return value
for c,names in {'644':['R_6_3','R_6_3_NULL','K0'],'662':['DP24','DP24_NULL','K0']}.items():
 for name in names:
  for language in ('all','en','fi'):
   population=[r for r in rows if r['cohort']==c and r['role']==name and (language=='all' or r['language']==language)]
   for scope in ('all','corner'):
    selected=[r for r in population if scope=='all' or r['corner']];key='/'.join((c,name,language,scope));entry={'n':len(selected),'allocated':len(population),'missing':0}
    for field in ('T','D','C','X','within','cross','repeated','maximum','diagonal'):
     vals=[r[field] for r in selected];entry[field]={'sum':sum(vals),'q025':nearest(vals,.025),'median':nearest(vals,.5),'q975':nearest(vals,.975)}
    uncertainty={}
    for i,field in ((1,'D'),(2,'C')):
     lo=[d[i][0] for d in draws[key] if d[i][0] is not None];hi=[d[i][1] for d in draws[key] if d[i][1] is not None]
     uncertainty[field]={'lower_band_draw_95':[nearest(lo,.025),nearest(lo,.975)],'upper_band_draw_95':[nearest(hi,.025),nearest(hi,.975)],'undefined_draws':2000-len(lo)}
    entry['bootstrap_band_uncertainty']=uncertainty;out[key]=entry
assert out==expected
print(json.dumps({'status':'PASS','tables':len(out),'reference_summary_json_exact':True,'draws_consumed':2000,'source':'serialized sufficient rows and independently checked draws'},indent=2))
