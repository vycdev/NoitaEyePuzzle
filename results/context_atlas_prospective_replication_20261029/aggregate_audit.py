"""Second aggregate reader, independent of aggregate.py."""
import json,math,statistics,sys
from pathlib import Path
p=Path(sys.argv[1]);rows=[json.loads(x) for x in (p/'scores.jsonl').read_text().splitlines()];out=json.loads((p/'summary.json').read_text());checks=0
for lang in ('all','en','fi'):
 for arm in ('TB3','AC3','DC3'):
  for ctl in (0,1):
   selected=[r for r in rows if r['model']==arm and r['control']==bool(ctl) and (lang=='all' or r['language']==lang)];tab=out['tables'][f'{lang}/{arm}/{ctl}']
   for field,v in tab['scalars'].items():
    a=sorted(r['scalars'][field] for r in selected if r['scalars'][field] is not None);n=len(a)
    assert v=={'n':n,'missing':len(selected)-n,'mean':sum(a)/n if n else None,'median':statistics.median(a) if n else None,'interval':[a[math.ceil(n*.025)-1],a[math.ceil(n*.975)-1]] if n else None} or (n and abs(v['mean']-sum(a)/n)<1e-12 and v['median']==statistics.median(a) and v['interval']==[a[math.ceil(n*.025)-1],a[math.ceil(n*.975)-1]] and v['missing']==len(selected)-n)
    checks+=1
   for name,v in tab['floors'].items():
    x=[r['structure']['hits'][name] for r in selected];assert v=={'hits':x.count(True),'unknown':x.count(None),'total':len(x)};checks+=1
   assert tab['triangle_vetoes']==sum(r['structure']['triangle_failures']>0 for r in selected)
 for arm in ('AC3','DC3'):
  for ctl in (0,1):
   diffs=[];missing=0
   for r in rows:
    if r['model']!=arm or r['control']!=bool(ctl) or (lang!='all' and r['language']!=lang):continue
    ref=next(t for t in rows if t['trial']==r['trial'] and t['model']=='TB3' and t['control']==bool(ctl));a=r['scalars']['E8'];b=ref['scalars']['E8']
    if a is None or b is None:missing+=1
    else:diffs.append(b-a)
   z=out['paired_E8'][f'{lang}/{arm}/{ctl}'];assert z['n']==len(diffs) and z['missing']==missing and z['positive']==sum(x>1e-12 for x in diffs) and z['negative']==sum(x< -1e-12 for x in diffs) and z['ties']==sum(abs(x)<=1e-12 for x in diffs)
   if diffs:assert abs(z['mean']-sum(diffs)/len(diffs))<1e-12 and z['median']==statistics.median(diffs)
   checks+=1
print(json.dumps({'status':'PASS','checks':checks,'rows':len(rows)}))
