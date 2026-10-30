import collections, datetime, json, pathlib, time
import census648 as C
from bootstrap648 import bootstrap
start=time.monotonic();assert time.time()+1200<1793366076
packets=list(C.load_selected());assert len(packets)==1536
rows=[]
for i,p in enumerate(packets):
 rows.append(C.measure(p))
 if i%96==0:assert time.time()+1200<1793366076
assert len(rows)==1536 and len({(x['trial'],x['id']) for x in rows})==1536
(C.G/'rows.json').write_text(json.dumps(rows,sort_keys=True)+'\n')
# Numeric summary exists on disk before reading saved 632 reconstruction targets.
raw=C.writer(rows,C.G/'numeric_summary');assert raw['status']=='success'
b={}
for lang in ('all','en','fi'):
 selected=rows if lang=='all' else [r for r in rows if r['language']==lang]
 b[lang]=bootstrap(selected)
final=C.writer(rows,C.G/'full',bootstrap=b);assert final['status']=='success'
# Compare saved targets and full lag/graph fields only after own numeric output.
path=pathlib.Path('/Users/vycdev/code/NoitaEyePuzzle/results/action_strength_dose_v2_20261030/generated/confirmation/scores.jsonl')
scores={}
with path.open() as f:
 for line in f:
  x=json.loads(line)
  if x['id'] in C.ARMS:scores[x['trial'],x['id']]=x
bad=[]
for r in rows:
 x=scores[r['trial'],r['id']]
 for k in ('S2','passages','extras','closures','closure_status','noncommuting','triangle_agreements','triangle_failures','max_offsets'):
  if r[k]!=x[k]:bad.append([r['trial'],r['id'],k,r[k],x[k]])
 for k,other in [('lag_hits','lag_counts'),('lag_opportunities','opportunities'),('J5','joint'),('C5','group_corner'),('J6','six_joint')]:
  if r[k]!=x[other]:bad.append([r['trial'],r['id'],k])
assert not bad,bad[:5]
reference={'R_6_3':(282,90),'R_6_3_NULL':(337,9),'K0':(239,18)}
summary=final['summary']['strata'];targets={}
for a,(j,c) in reference.items():
 v=summary['all:'+a]['counts'];targets[a]={'J5':v['J5'],'R':v['R'],'C5':v['C5'],'matches_632_J5_C5':(v['J5'],v['C5'])==(j,c)}
assert all(v['matches_632_J5_C5'] for v in targets.values())
receipt={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'elapsed_seconds':time.monotonic()-start,'blocks':512,'carriers':len(rows),'reconstruction_targets':targets,'saved_field_differences':len(bad),'two_independent_lag_counter_arrays':1536,'numeric_summary_before_comparison':True}
(C.ROOT/'CENSUS_CHECKPOINT.json').write_text(json.dumps(receipt,indent=2,sort_keys=True)+'\n');print(json.dumps(receipt,indent=2))
