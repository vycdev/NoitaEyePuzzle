import json,statistics
from study import ROOT
D=json.loads((ROOT/'generated'/'informed.json').read_text());C=json.loads((ROOT/'COMPARISON.json').read_text()); groups={}; pooled={}
for r in D['rows']:
 for label in ('all',r['language']):
  for metric in ('named2','named3','anon2','anon3'):
   key=f"{r['A']}_{label}_{metric}";groups.setdefault(key,[]).append(r[metric])
for key,vals in groups.items():
 v=C['descriptive'][key]; assert v['n']==len(vals) and v['wins']==sum(x>0 for x in vals) and v['ties']==sum(x==0 for x in vals) and v['median']==statistics.median(vals)
for A in range(2,9):
 rows=[r for r in D['heldout'] if r['A']==A];n=sum(r['n'] for r in rows)
 for order in ('2','3'):pooled[f'{A}_{order}']=sum(r[order]*r['n'] for r in rows)/n
(ROOT/'AGGREGATE_VERIFICATION.json').write_text(json.dumps({'groups':len(groups),'result':'PASS','pooled_bits_per_token':pooled,'pooled_denominator':sum(r['n'] for r in D['heldout'] if r['A']==2)},indent=2)+'\n')
print('aggregation pass',len(groups),'pooled denominator',sum(r['n'] for r in D['heldout'] if r['A']==2))
