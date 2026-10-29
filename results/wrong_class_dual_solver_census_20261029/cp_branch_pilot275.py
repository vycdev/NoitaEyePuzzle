#!/usr/bin/env python3
import datetime,hashlib,json,time,random
from ortools.sat.python import cp_model
from model235 import HERE,SRC,canonical,key_with_pairs,replay
from cp275 import build
c=json.loads((SRC/'generated/case_223000000.json').read_text());g=HERE/'generated';out=[]
for setting in range(16):
 m,d,idx,texts=build(c['key'],c['ciphertext'],[c['truth']]);rng=random.Random(27500+setting)
 if setting<8:
  for z,domain in zip(idx,d):m.add_hint(z,rng.randrange(len(domain)))
 else:
  variables=idx if setting<12 else list(dict.fromkeys(x for row in texts for x in row))
  m.add_decision_strategy(variables,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE if setting%2==0 else cp_model.SELECT_MAX_VALUE)
 s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=30;s.parameters.random_seed=27500+setting
 if setting>=8:s.parameters.search_branching=cp_model.FIXED_SEARCH
 t=time.monotonic();status=s.solve(m);entry={'setting':setting,'status':s.status_name(status),'seconds':time.monotonic()-t}
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  pairs=[d[i][s.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(c['key'],pairs);rows=[[s.value(x) for x in row] for row in texts];assert replay(key,rows)==c['ciphertext'] and canonical(rows)!=canonical(c['truth']);entry.update(plaintext=rows,pairs=key['pairs'])
 out.append(entry);print(setting,entry['status'],round(entry['seconds'],2),flush=True)
p=g/'cp_branch_pilot.json';p.write_text(json.dumps(out,sort_keys=True)+'\n');seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'settings':16,'limit_per_solve':30,'total_solver_seconds':sum(x['seconds'] for x in out),'description':'8 random action hints independent of any true or known key, 8 fixed variable/value branching rules; no restriction of solutions'};(HERE/'CP_BRANCH_SEAL275.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n')
known={canonical(x['plaintext']) for x in c['raw']['classes']};matches=[x['setting'] for x in out if 'plaintext'in x and canonical(x['plaintext']) in known];(HERE/'CP_BRANCH_COMPARISON275.json').write_text(json.dumps({'matches':matches,'seal_sha256':seal['sha256']},indent=2,sort_keys=True)+'\n');print('matches',matches,flush=True)
