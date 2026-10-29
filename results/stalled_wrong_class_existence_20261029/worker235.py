#!/usr/bin/env python3
import json,sys,time,datetime,tempfile
from model235 import *
from sat235 import Encoder
from pysat.solvers import Solver
tempfile.tempdir=str(HERE/'generated')
id=int(sys.argv[1]);case=json.loads((SRC/f'generated/case_{id}.json').read_text());t=time.monotonic();g=HERE/'generated';enc=Encoder(case['key'],case['ciphertext'],[case['truth']]);p=g/f'{id}.cnf';pins=enc.export(p)
dom={'case':id,'action_counts':[len(d) for d in enc.dom],'factors_per_letter':3025,'distinct_products_before_ejection':1321,'model':pins,'seed':'CaDiCaL default deterministic','solver':'pysat cadical195','utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'build_seconds':time.monotonic()-t}
(g/f'{id}.domain.json').write_text(json.dumps(dom,indent=2,sort_keys=True)+'\n')
with Solver(name='cd195',bootstrap_with=enc.cnf.clauses,with_proof=True) as s:
 started=time.monotonic();sat=s.solve();duration=time.monotonic()-started
 if sat:
  key,rows=enc.decode(s.get_model());assert canonical(rows)!=canonical(case['truth']);r={'status':'SAT','pairs':key['pairs'],'plaintext':rows,'solver_seconds':duration,'cnf_sha256':pins['sha256']}
 else:
  proof=s.get_proof()+['0'];(g/f'{id}.proof').write_text('\n'.join(proof)+'\n');r={'status':'UNSAT','solver_seconds':duration,'cnf_sha256':pins['sha256']}
(g/f'{id}.raw.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
