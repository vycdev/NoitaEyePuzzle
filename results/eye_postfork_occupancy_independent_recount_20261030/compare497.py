#!/usr/bin/env python3
import hashlib,json,sys
from pathlib import Path
P=Path('results/eye_postfork_occupancy_independent_recount_20261030');G=P/'generated'
prior=Path('results/eye_first_hazard_schema_safe_recount_20261030/COUNTS.json')
def h(b):return hashlib.sha256(b).hexdigest()
def build():
 c=json.loads((G/'sealed/counts.json').read_bytes());raw=prior.read_bytes();assert len(raw)==495307 and h(raw)=='3f600c7b9870e6207c9528163b1af8e2054cf8238dfd2f5ae5a917ffbd337fe2';p=json.loads(raw)
 expected=[(4,144),(11,144),(17,288),(34,576),(17,1152)]
 actual=[(x['equalities'],x['opportunities']) for x in c['FULL']['bins'].values()]
 settings={'FULL':'full/none','DROP_DYAD':'drop_pair/none','DROP_BODIES':'drop_bodies/none'}
 checks={}
 for key,name in settings.items():
  matches=[x for x in p if x['setting']==name];assert len(matches)==1,(name,[x['setting'] for x in p]);old=matches[0]
  checks[key]=all((a['equalities'],a['opportunities'],a['first_events'],a['first_risk'])==(b['recurrent'],b['opportunities'],b['events'],b['risk']) for a,b in zip(c[key]['lags'],old['lags']))
 x=c['FULL'];s=x['through32'];e=sum(v['equalities'] for v in list(x['bins'].values())[:2]);
 return {'published_bins_expected':expected,'observed_bins':actual,'published_match':actual==expected,'S2':[s['equalities'],s['opportunities']],'E8':[e,s['equalities']],'published_S2_E8_match':(s['equalities'],s['opportunities'],e)==(66,1152,15),'prior_path':str(prior),'prior_sha256':h(raw),'prior_64_rows_match':checks}
if __name__=='__main__':
 result=build();dest=Path(sys.argv[1]);dest.mkdir(parents=True,exist_ok=True);(dest/'comparison.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
