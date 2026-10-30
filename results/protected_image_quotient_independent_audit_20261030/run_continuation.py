import json, sys, time, hashlib
from pathlib import Path
import audit
import producer_consumer as pc
R=audit.ROOT
specs=json.loads(audit.SRC.read_text())['exact_carriers']
mode=sys.argv[1]
if mode=='freeze':
 audit.stamp('continuation_freeze')
 audit.jsonwrite(R/'CONTINUATION_FREEZE.json',{'utc':time.strftime('%Y-%m-%dT%H:%M:%SZ',time.gmtime()),'pins':{n:audit.hashfile(R/n) for n in ['audit.py','rehearse.py','producer_consumer.py','run_continuation.py','PRODUCER_SCHEMA_REHEARSAL.json']},'pilot':[specs[0]['name'],specs[-1]['name']],'carriers':[s['name'] for s in specs],'warning':'original pilot was already exposed and initial producer shape plus first rational horizon and first residual entry were inspected prior to census seal; no outcome blindness; not binding pre-exposure rehearsal','reserve_seconds':1200})
elif mode in ('pilot','census','rebuild'):
 audit.stamp('continuation_'+mode+'_start'); start=time.monotonic(); chosen=[specs[0],specs[-1]] if mode=='pilot' else specs
 out=[]; projections=[]
 for s in chosen:
  t=time.monotonic();r=audit.run(s);pc.verify_direct(s,r);out.append(r);projections.append(pc.projection(s,r));print(s['name'],len(r['states']),len(r['fibers']),round(time.monotonic()-t,3),flush=True)
 prefix=R/'generated'/('continuation_'+mode); prefix.mkdir(exist_ok=True)
 audit.jsonwrite(prefix/'CENSUS.json',out);audit.jsonwrite(prefix/'PROJECTIONS.json',projections)
 recovered=json.loads((prefix/'CENSUS.json').read_text());
 for s,r in zip(chosen,recovered):
  assert r==audit.run(s)
  assert pc.projection(s,r)==next(x for x in projections if x['name']==s['name'])
 pc.compare({r['name']:r for r in projections},json.loads((prefix/'PROJECTIONS.json').read_text()))
 elapsed=time.monotonic()-start
 audit.jsonwrite(R/(mode.upper()+'_CONTINUATION.json'),{'seconds':elapsed,'count':len(chosen),'build_serialize_compare_rebuild':True,'doubling_full_suite_estimate_seconds':elapsed*8 if mode=='pilot' else None,'reserve_seconds':1200,'files':{f.name:audit.hashfile(f) for f in prefix.iterdir() if f.is_file()}})
 audit.stamp('continuation_'+mode+'_end')
