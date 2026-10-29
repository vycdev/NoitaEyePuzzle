#!/usr/bin/env python3
"""Predeclared independent unhinted CP-SAT seeds; seal before catalog comparison."""
import datetime,hashlib,json,time
from ortools.sat.python import cp_model
from model235 import HERE,SRC,canonical,key_with_pairs,replay
from cp275 import build
c=json.loads((SRC/'generated/case_223000000.json').read_text());g=HERE/'generated';outputs=[]
for seed in range(280,320):
 m,d,idx,texts=build(c['key'],c['ciphertext'],[c['truth']]);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=20;s.parameters.random_seed=seed;s.parameters.randomize_search=True;t=time.monotonic();status=s.solve(m);entry={'seed':seed,'status':s.status_name(status),'solver_seconds':time.monotonic()-t}
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  pairs=[d[i][s.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(c['key'],pairs);rows=[[s.value(x) for x in row] for row in texts];assert replay(key,rows)==c['ciphertext'] and canonical(rows)!=canonical(c['truth']);entry.update(plaintext=rows,pairs=key['pairs'])
 outputs.append(entry);(g/'cp_retry_progress.json').write_text(json.dumps(outputs,sort_keys=True)+'\n');print(f'seed {seed} {entry["status"]} {entry["solver_seconds"]:.2f}',flush=True)
p=g/'cp_retry_sealed.json';p.write_text(json.dumps(outputs,sort_keys=True)+'\n');seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'seeds':list(range(280,320)),'limit_per_seed_seconds':20,'solver_seconds_total':sum(x['solver_seconds'] for x in outputs),'successful':sum('plaintext' in x for x in outputs),'warning':'repeated exploratory pilot attempts; no target class used as hint; outputs sealed before comparison'};(HERE/'CP_RETRY_SEAL275.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n')
known={canonical(x['plaintext']) for x in c['raw']['classes']};matches=[x['seed'] for x in outputs if 'plaintext' in x and canonical(x['plaintext']) in known];result={'matches':matches,'catalogued_classes':len(known),'seal_sha256':seal['sha256']};(HERE/'CP_RETRY_COMPARISON275.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result),flush=True)
