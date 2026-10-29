#!/usr/bin/env python3
import datetime,hashlib,json,time
from ortools.sat.python import cp_model
from model235 import HERE,SRC,canonical,key_with_pairs,replay
from cp275 import build
out=[]
for case in (223000000,223000002):
 c=json.loads((SRC/f'generated/case_{case}.json').read_text());m,d,idx,texts=build(c['key'],c['ciphertext'],[c['truth']]);m.add_decision_strategy(idx,cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=60;s.parameters.random_seed=27509;s.parameters.search_branching=cp_model.FIXED_SEARCH;t=time.monotonic();status=s.solve(m);r={'case':case,'status':s.status_name(status),'solver_seconds':time.monotonic()-t,'model_sha256':hashlib.sha256(str(m.proto).encode()).hexdigest()}
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  pairs=[d[i][s.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(c['key'],pairs);rows=[[s.value(x) for x in row] for row in texts];assert replay(key,rows)==c['ciphertext'] and canonical(rows)!=canonical(c['truth']);r.update(plaintext=rows,pairs=key['pairs'])
 out.append(r);print(case,r['status'],round(r['solver_seconds'],3),flush=True)
g=HERE/'generated';p=g/'cp_fixed_pilot.json';p.write_text(json.dumps(out,sort_keys=True)+'\n');seal={'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'setting':'fixed action order, max value, seed 27509','budget_seconds':60};(HERE/'CP_FIXED_PILOT_SEAL275.json').write_text(json.dumps(seal,indent=2)+'\n')
c=json.loads((SRC/'generated/case_223000000.json').read_text());known={canonical(x['plaintext']) for x in c['raw']['classes']};ok=out[0]['status'] in ('OPTIMAL','FEASIBLE') and canonical(out[0]['plaintext']) in known;zero=out[1]['status']=='INFEASIBLE';result={'known_class_found':ok,'zero_infeasible':zero,'solver_seconds':[x['solver_seconds'] for x in out],'seal_sha256':seal['sha256']};(HERE/'CP_FIXED_PILOT_RESULT275.json').write_text(json.dumps(result,indent=2)+'\n');print(result,flush=True)
