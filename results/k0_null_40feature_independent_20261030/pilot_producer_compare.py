"""Compare only sealed pilot vectors against completed 326 producer, after sealing."""
import hashlib,json,sys
from pathlib import Path
O=Path(__file__).resolve().parent;root=O.parents[1];seal=json.loads((O/'PILOT_VECTOR_SEAL.json').read_text())
for pin in seal['files']:
 b=Path(pin['path']).read_bytes();assert hashlib.sha256(b).hexdigest()==pin['sha256']
sys.path.insert(0,str(root/'results/discriminator_ceiling_v2_20261029'))
from features import features
runs=[json.loads((O/f'PILOT_NULL_{i}.json').read_text()) for i in range(8)]+[json.loads((O/'PILOT_POSITIVE.json').read_text())]
count=integer_checks=integer_mismatches=float_checks=float_nonexact=float_mismatches=0;max_abs=0.;witness=[]
ints={'S.context3_opportunities','S.context3_consistent_pairs','S.context3_has_opportunity'}
for r in runs:
 rows=[json.loads(x) for x in Path(r['packets']['path']).read_text().splitlines()];vec=json.loads(Path(r['vectors']['path']).read_text());assert len(rows)==len(vec)
 for q,c in zip(rows,vec):
  v,_=features(q['S'],H=q['H']);count+=1
  for name,x in c['vector'].items():
   y=v[name];delta=abs(float(x)-float(y))
   if name in ints:
    integer_checks+=1;bad=(x!=y);integer_mismatches+=bad
   else:
    float_checks+=1;float_nonexact+=x!=y;bad=delta>1e-12;float_mismatches+=bad;max_abs=max(max_abs,delta)
   if bad and len(witness)<30:witness.append(dict(trial=q['trial'],arm=q['id'],feature=name,independent=x,producer=y,difference=float(x)-float(y)))
(O/'PILOT_PRODUCER_COMPARISON.json').write_text(json.dumps(dict(packets=count,integer_checks=integer_checks,integer_mismatches=integer_mismatches,float_checks=float_checks,float_nonexact=float_nonexact,float_mismatches_over_1e_12=float_mismatches,max_abs_float_difference=max_abs,witnesses=witness),indent=2)+'\n')
print('Done',count,'packets',integer_mismatches,float_mismatches,flush=True)
