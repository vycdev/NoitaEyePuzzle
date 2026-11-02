"""Recover instrumentation already serialized by frozen solvers; no search change."""
import json,csv
from pathlib import Path
D=Path(__file__).resolve().parent;G=D/'generated'
FIELDS=['native_queries','external_conflicts','reason_requests','lazy_clause_hist','certified_clauses','model_blocks','primary_variables']
for path in [D/'PILOT.json',D/'CURVE.json',D/'REFUTE.json']:
 if not path.exists():continue
 data=json.loads(path.read_text())
 for r in data.get('rows',[])+data.get('positive_rows',[]):
  z=json.loads((G/'outputs'/(r['id']+'_'+r['arm']+'.json')).read_text())
  for k in FIELDS:
   if k in z:r[k]=z[k]
 path.write_text(json.dumps(data,sort_keys=True,indent=2)+'\n')
 if path.stem in ['CURVE','REFUTE']:
  rows=data.get('positive_rows',[])+data.get('rows',[])
  if rows:
   keys=[k for k in rows[0]if not isinstance(rows[0][k],(dict,list))]
   with path.with_suffix('.csv').open('w')as f:
    writer=csv.DictWriter(f,keys,extrasaction='ignore',lineterminator='\n');writer.writeheader();writer.writerows(rows)
