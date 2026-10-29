import json,math,statistics,collections,hashlib,sys
from pathlib import Path
from compare import leaves
from row_projection import project
from historical_shape import stage
out=Path(__file__).resolve().parent;base=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/sg4_context_gate_test_20261029');rows=[json.loads(x) for x in (out/'generated/independent_rows.jsonl').open()];h=[json.loads(x) for x in (base/'generated/pilot_scores.jsonl').open()];p=json.loads((base/'PILOT.json').read_text());rec=json.loads((out/'generated/reconstructed_pilot.json').read_text());cap=json.loads((base/'CAPABILITY.json').read_text());maxdiff=0;nonzero=0;maxpath='';counts=0
for x,y,prefix in [(p,rec,'pilot')]+[(a,project(b),str(i)) for i,(a,b) in enumerate(zip(h,rows))]:
 a=dict(leaves(x));b=dict(leaves(y))
 for k in a.keys()&b.keys():
  v,w=a[k],b[k]
  if isinstance(v,(float,int)) and not isinstance(v,bool) and isinstance(w,(float,int)) and not isinstance(w,bool):
   dif=abs(v-w);counts+=1
   if dif:nonzero+=1
   if dif>maxdiff:maxdiff=dif;maxpath=prefix+k
clean=out/'generated/clean';clean.mkdir(exist_ok=True);text=json.dumps(stage(rows),indent=2,allow_nan=True)+'\n';(clean/'reaggregate.json').write_text(text);assert text==(out/'generated/reconstructed_pilot.json').read_text()
results={}
for arm in ('SG4','TB3'):
 c=rec['cells'][arm];rr=[r for r in rows if r['id']==arm];results[arm]=dict(floors={k:v['hits'] for k,v in c['card']['structure'].items()},closure_status=dict(collections.Counter(r['closure_status'] for r in rr)),doubles=c['card']['doubles'],S2=c['S2'],b=c['card']['scalars']['b']['median'],E8=c['E8']['median'],card_v3=c['card_v3'],cohort_v5=c['provisional_cohort_v5'],onset=c['counts']['onset_corner'])
summary=dict(comparison_numeric_values=counts,nonzero_rounding_differences=nonzero,max_absolute_difference=maxdiff,max_difference_path=maxpath,paired=rec['paired_test'],criteria=rec['binding'],variance=rec['paired_variance'],proxy_variance=cap.get('proxy_variance'),arms=results,clean_reaggregation='byte-identical')
(out/'SUMMARY.json').write_text(json.dumps(summary,indent=2,allow_nan=True)+'\n');print(json.dumps(summary,indent=2,allow_nan=True))
