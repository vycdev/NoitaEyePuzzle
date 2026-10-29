#!/usr/bin/env python3
import sys,json,time,hashlib,tempfile,os
from model235 import HERE,SRC,key_with_pairs,replay,canonical
from sat235 import Encoder
from cp275 import build
from ortools.sat.python import cp_model
from pysat.solvers import Solver

tempfile.tempdir=str(HERE/'generated'); caseid=int(sys.argv[1]); backend=sys.argv[2]; g=HERE/'generated'; b=time.monotonic(); c=json.loads((SRC/f'generated/case_{caseid}.json').read_text());k=c['key'];ct=c['ciphertext']
if backend=='cp':
 m,dom,indices,texts=build(k,ct,[c['truth']]);m.add_decision_strategy(indices,cp_model.CHOOSE_FIRST,cp_model.SELECT_MAX_VALUE); data=str(m.proto).encode();path=g/f'{caseid}_cp.model';path.write_bytes(data); meta={'sha256':hashlib.sha256(data).hexdigest(),'bytes':len(data),'domain_sizes':[len(x) for x in dom],'build_seconds':time.monotonic()-b};s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=900;s.parameters.random_seed=27509;s.parameters.search_branching=cp_model.FIXED_SEARCH
 print(json.dumps(meta),flush=True);start=time.monotonic();status=s.solve(m);raw={'status':s.status_name(status),'solver_seconds':time.monotonic()-start,'branches':s.num_branches,'conflicts':s.num_conflicts}
 if status in (cp_model.FEASIBLE,cp_model.OPTIMAL):
  pairs=[dom[i][s.value(z)][1] for i,z in enumerate(indices)];key=key_with_pairs(k,pairs);rows=[[s.value(x) for x in row] for row in texts];assert replay(key,rows)==ct and canonical(rows)!=canonical(c['truth']);raw.update(pairs=key['pairs'],plaintext=rows)
else:
 e=Encoder(k,ct,[c['truth']]);meta=e.export(g/f'{caseid}_sat.cnf');meta.update(domain_sizes=[len(x) for x in e.dom],build_seconds=time.monotonic()-b)
 with Solver(name='cd195',bootstrap_with=e.cnf.clauses,with_proof=True) as s:
  print(json.dumps(meta),flush=True);start=time.monotonic();sat=s.solve();raw={'status':'SAT' if sat else 'UNSAT','solver_seconds':time.monotonic()-start}
  if sat:
   key,rows=e.decode(s.get_model());assert canonical(rows)!=canonical(c['truth']);raw.update(pairs=key['pairs'],plaintext=rows)
  else:
   path=g/f'{caseid}_sat.proof';path.write_text('\n'.join(s.get_proof()+['0'])+'\n');raw['proof_sha256']=hashlib.sha256(path.read_bytes()).hexdigest()
raw['model_sha256']=meta['sha256'];tmp=g/f'{caseid}_{backend}.raw.tmp';tmp.write_text(json.dumps(raw,sort_keys=True)+'\n');os.replace(tmp,g/f'{caseid}_{backend}.raw.json')
