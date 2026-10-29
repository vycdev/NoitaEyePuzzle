#!/usr/bin/env python3
"""Unhinted enumeration: seal outputs before comparing historical control classes."""
import json,time,hashlib,datetime,tempfile
from ortools.sat.python import cp_model
from pysat.solvers import Solver
from model235 import HERE,SRC,canonical,key_with_pairs,replay
from cp275 import build
from sat235 import Encoder
tempfile.tempdir=str(HERE/'generated');g=HERE/'generated';c=json.loads((SRC/'generated/case_223000000.json').read_text());out={'cp':[],'sat':[]};begin=time.monotonic()
# Fixed three searches of 20 solver seconds; seeds fixed before any comparison.
for seed in (276,277,278):
 m,d,idx,texts=build(c['key'],c['ciphertext'],[c['truth']]);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=20;s.parameters.random_seed=seed;s.parameters.randomize_search=True;t=time.monotonic();status=s.solve(m);r={'seed':seed,'status':s.status_name(status),'seconds':time.monotonic()-t}
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  pairs=[d[i][s.value(z)][1] for i,z in enumerate(idx)];key=key_with_pairs(c['key'],pairs);rows=[[s.value(x) for x in row] for row in texts];assert replay(key,rows)==c['ciphertext'] and canonical(rows)!=canonical(c['truth']);r['plaintext']=rows
 out['cp'].append(r)
# Enumerate up to 20 distinct classes with the same formula, adding only previous output classes.
seen=[];sat_solver_seconds=0
for j in range(20):
 e=Encoder(c['key'],c['ciphertext'],[c['truth']]+seen)
 with Solver(name='cd195',bootstrap_with=e.cnf.clauses) as s:
  t=time.monotonic();success=s.solve();seconds=time.monotonic()-t;sat_solver_seconds+=seconds
  if not success:break
  key,rows=e.decode(s.get_model());assert canonical(rows)!=canonical(c['truth']) and canonical(rows) not in [canonical(x) for x in seen];seen.append(rows);out['sat'].append({'seconds':seconds,'plaintext':rows})
  if sat_solver_seconds>=60:break
p=g/'known_pilot_sealed.json';p.write_text(json.dumps(out,sort_keys=True)+'\n');seal={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'sha256':hashlib.sha256(p.read_bytes()).hexdigest(),'cp_runs':len(out['cp']),'sat_runs':len(out['sat']),'cp_solver_seconds':sum(x['seconds'] for x in out['cp']),'sat_solver_seconds':sat_solver_seconds,'elapsed_seconds':time.monotonic()-begin,'settings':'CP seeds 276–278 at 20 seconds each, CaDiCaL enumerate at most 20 classes; no target classes used in search'};(HERE/'KNOWN_PILOT_SEAL275.json').write_text(json.dumps(seal,indent=2,sort_keys=True)+'\n')
# Historical classes used only after sealed output.
known={canonical(x['plaintext']) for x in c['raw']['classes']};result={b:sum(canonical(x['plaintext']) in known for x in out[b] if 'plaintext' in x) for b in out};result['known_class_count']=len(known);result['seal_sha256']=seal['sha256'];(HERE/'KNOWN_PILOT_COMPARISON275.json').write_text(json.dumps(result,indent=2,sort_keys=True)+'\n');print(json.dumps(result),flush=True)
