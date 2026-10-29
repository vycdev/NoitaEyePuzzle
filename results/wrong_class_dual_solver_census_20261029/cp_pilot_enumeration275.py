#!/usr/bin/env python3
import json,datetime,hashlib,time
from ortools.sat.python import cp_model
from model235 import HERE,SRC,canonical,key_with_pairs,replay
from cp275 import build
c=json.loads((SRC/'generated/case_223000000.json').read_text());m,d,idx,texts=build(c['key'],c['ciphertext'],[c['truth']]);g=HERE/'generated'
class Gather(cp_model.CpSolverSolutionCallback):
 def __init__(self):super().__init__();self.seen=set();self.rows=[];self.solutions=0
 def on_solution_callback(self):
  self.solutions+=1;rows=[[self.value(x) for x in row] for row in texts];sig=canonical(rows)
  if sig not in self.seen:
   pairs=[d[i][self.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(c['key'],pairs);assert replay(key,rows)==c['ciphertext'] and sig!=canonical(c['truth']);self.seen.add(sig);self.rows.append(rows)
  if len(self.rows)>=100:self.stop_search()
s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=279;s.parameters.max_time_in_seconds=60;s.parameters.enumerate_all_solutions=True;cb=Gather();t=time.monotonic();status=s.solve(m,cb);duration=time.monotonic()-t
p=g/'cp_pilot_enumeration.json';p.write_text(json.dumps({'rows':cb.rows},sort_keys=True)+'\n');seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'solver_seconds':duration,'status':s.status_name(status),'solutions':cb.solutions,'distinct_classes':len(cb.rows),'seed':279,'budget':60,'max_classes':100};(HERE/'CP_PILOT_ENUMERATION_SEAL275.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n')
known={canonical(x['plaintext']) for x in c['raw']['classes']};result={'catalogued_matches':sum(canonical(x) in known for x in cb.rows),'known_classes':len(known),'seal_sha256':seal['sha256']};(HERE/'CP_PILOT_ENUMERATION_COMPARISON275.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps({**seal,**result}),flush=True)
