"""Independent reconstruction of supplementary quantiles and matched contrasts."""
import json,pathlib,statistics,math
from common701 import *
from runner731 import ARMS
clock('supplement_independent_before');alloc={int(k):v for k,v in load(G/'main/allocation.json').items()};data=list(rows(G/'main/rows.jsonl'));groups={(r['id'],r['trial']):r for r in data};out={};floor=['passages','extras','closures','noncommuting','triangle_agreements']
def qs(values):
 v=sorted(x for x in values if x is not None);return [v[max(0,min(len(v)-1,math.ceil(p*len(v))-1))] if v else None for p in (.025,.25,.5,.75,.975)]
for lang in ['all','en','fi']:
 out[lang]={}
 for arm in ARMS:
  ids=[t for t in alloc if lang=='all' or alloc[t]['language']==lang];v=[groups[arm,t] for t in ids if (arm,t) in groups];p=[t for t in ids if (arm,t) in groups and (arm+'_NULL',t) in groups]
  q={k:qs([r[k] for r in v]) for k in ('R','J','M','S2')}
  for i in range(5):q['occupancy_'+str(i+1)]=qs([r['occupancy'][i] for r in v])
  differences=[statistics.median([groups[arm,t]['occupancy'][i]-groups[arm+'_NULL',t]['occupancy'][i] for t in p]) if p else None for i in range(5)]
  fs={f:{'original':sum(groups[arm,t]['hits'][f] for t in p),'null':sum(groups[arm+'_NULL',t]['hits'][f] for t in p)} for f in floor}
  out[lang][arm]=dict(allocated=len(ids),completed=len(v),common_null_pairs=len(p),occupancy_paired_median_differences=differences,floor_common_pairs=fs,quantiles=q,closure_UNKNOWN=sum(r['closure_status']=='UNKNOWN' for r in v),triangle_conflicts=sum(bool(r['triangle_failures']) for r in v))
assert out==load(D/'MAIN_SUPPLEMENT.json')
main=load(D/'MAIN_SUMMARY.json');lines=['|Scope|Arm|Allocated/completed|P/X/C/NC/T on common null pairs (original / null)|Five pooled occupancy bins|Five median paired occupancy differences vs own null|Closure UNKNOWN / triangle conflicts|','|---|---|---:|---|---|---|---|']
for lang,arms in out.items():
 for arm,r in arms.items():
  pairs='; '.join(str(r['floor_common_pairs'][f]['original'])+'/'+str(r['floor_common_pairs'][f]['null']) for f in floor)
  cells=[lang,arm,str(r['completed'])+'/'+str(r['allocated']),pairs,main[lang][arm]['occupancy'],r['occupancy_paired_median_differences'],str(r['closure_UNKNOWN'])+'/'+str(r['triangle_conflicts'])];lines.append('|'+ '|'.join(map(str,cells))+'|')
assert '\n'.join(lines)+'\n'==(D/'MAIN_SUPPLEMENT.md').read_text()
save('SUPPLEMENT_AUDIT.json',dict(status='PASS',json='all fields exact',markdown='exact bytes',rows=len(data)));clock('supplement_independent_checkpoint')
