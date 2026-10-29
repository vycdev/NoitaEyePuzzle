#!/usr/bin/env python3
import json,datetime
from model235 import HERE,SRC,canonical
from routes275 import process,audit
results=[]
for case in (223000000,223000002):
 z=process(case,'cp',60);v=audit(case,'cp',z);raw=z.get('raw',{});assert raw.get('solver_seconds',61)<60
 if case==223000000:
  c=json.loads((SRC/f'generated/case_{case}.json').read_text());known={canonical(x['plaintext']) for x in c['raw']['classes']};assert v['status']=='WITNESS' and canonical(raw['plaintext']) in known
 else:assert v['status']=='UNSAT_UNVERIFIED' and raw['status']=='INFEASIBLE'
 results.append({'case':case,'status':raw['status'],'solver_seconds':raw['solver_seconds'],'audit':v,'model_sha256':z['meta']['sha256']})
(HERE/'PRODUCTION_CP_PILOT275.json').write_text(json.dumps({'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'results':results,'known_class_found_unhinted':True},indent=2,sort_keys=True)+'\n')
