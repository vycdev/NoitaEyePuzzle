import json,pathlib,math
from redteam660 import reduce
P=pathlib.Path(__file__).parent;rows=json.loads((P/'generated/rows.json').read_text());out={}
for s in sorted({x['study'] for x in rows}):
 for a in sorted({x['arm'] for x in rows if x['study']==s}):
  sub=[x for x in rows if x['study']==s and x['arm']==a and x['status']=='OK']
  for label,pred in [('0',lambda n:n==0),('1-44',lambda n:1<=n<=44),('45-95',lambda n:45<=n<=95),('>95',lambda n:n>95)]:
   z=[reduce(r['v']) for r in sub if pred(sum(c for c,_ in r['v']))];
   def q(metric):
    v=sorted(x[metric] for x in z if x[metric] is not None);return [v[math.ceil(len(v)*p)-1] for p in (.025,.5,.975)] if v else None
   out[s+'/'+a+'/'+label]={'n':len(z),'undefined':sum(x['T2'] is None for x in z),'T2_quantiles':q('T2'),'D2_quantiles':q('D2')}
(P/'S2_STRATA.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
