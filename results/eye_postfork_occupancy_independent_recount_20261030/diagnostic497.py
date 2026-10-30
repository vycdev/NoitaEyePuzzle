#!/usr/bin/env python3
# Post-seal diagnostic only. Does not repair or regrade the frozen comparator.
import hashlib,json,sys
from pathlib import Path
P=Path('results/eye_postfork_occupancy_independent_recount_20261030')
old=Path('results/eye_first_hazard_schema_safe_recount_20261030/COUNTS.json').read_bytes()
assert len(old)==495307 and hashlib.sha256(old).hexdigest()=='3f600c7b9870e6207c9528163b1af8e2054cf8238dfd2f5ae5a917ffbd337fe2'
p=json.loads(old);c=json.loads((P/'generated'/sys.argv[1]/'counts.json').read_bytes())
settings={'FULL':'FULL/none','DROP_DYAD':'DROP_PAIR_E1_W1/none','DROP_BODIES':'DROP_BOTH_BODIES_E1_W1/none'}
checks={}
for name,prior in settings.items():
 oldrow=next(x for x in p if x['setting']==prior)
 checks[name]=all((a['equalities'],a['opportunities'],a['first_events'],a['first_risk'])==(b['recurrent'],b['opportunities'],b['events'],b['risk']) for a,b in zip(c[name]['lags'],oldrow['lags'])) and len(oldrow['lags'])==64
x=c['FULL']; bins=[[x['bins'][k]['equalities'],x['bins'][k]['opportunities']] for k in ['1-4','5-8','9-16','17-32','33-64']];s=x['through32'];e=sum(x['bins'][k]['equalities'] for k in ['1-4','5-8']);out={'published_bins':bins,'published_match':bins==[[4,144],[11,144],[17,288],[34,576],[17,1152]],'S2':[s['equalities'],s['opportunities']],'E8':[e,s['equalities']],'prior_rows_match':checks,'prior_sha256':hashlib.sha256(old).hexdigest(),'status':'DIAGNOSTIC_ONLY; frozen comparison failed'}
(P/'generated'/sys.argv[1]/'diagnostic.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n');print(json.dumps(out))
