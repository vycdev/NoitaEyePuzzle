#!/usr/bin/env python3
import json,time,datetime,hashlib,itertools
from pathlib import Path
from model235 import *
from sat235 import Encoder
from proof235 import check
from pysat.solvers import Solver

def dump(name,x):HERE.joinpath(name).write_text(json.dumps(x,indent=2,sort_keys=True)+'\n')
# Checker recognizes only RUP, and rejects invalid and incomplete proofs.
assert check([[1],[-1]],['0'])[0]
assert not check([[1,2]],['3 0','0'])[0]
assert not check([[1,2]],['0'])[0]
assert not check([[1],[-1]],[])[0]

# Independent enumerator from saved tiny comparison; compare full projected SAT classes.
results=[]
for record in json.loads((HERE/'TINY_CONTROLS.json').read_text()):
 n=record['n'];k={'n':n,'a':2,'m':2,'deck':list(range(n)),'S':list(range(1,n))+[0],'read':[0,1]};ct=record['ciphertext'];found=[];proof_receipt=None
 while True:
  enc=Encoder(k,ct,found)
  with Solver(name='cd195',bootstrap_with=enc.cnf.clauses,with_proof=True) as s:
   sat=s.solve()
   if sat:
    key,rows=enc.decode(s.get_model());assert canonical(rows) not in [canonical(x) for x in found];found.append(rows)
   else:
    proof=s.get_proof()+['0'];ok,why=check(enc.cnf.clauses,proof);assert ok,(record,proof[:10],why);proof_receipt={'steps':len(proof),'checked':ok,'corrupted_rejected':not check(enc.cnf.clauses,['BAD']+proof)[0]}
    # A spurious RUP step could be implied; force invalid syntax for corruption detection.
    assert not check(enc.cnf.clauses,['BAD']+proof)[0]
    break
 assert len(found)==record['classes'];results.append({'n':n,'ciphertext':ct,'classes':len(found),'proof':proof_receipt})
dump('SAT_TINY_CONTROLS.json',results)
dump('CHECKPOINT_SAT_TINY.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})

# Full-size supplied key, and a production CNF with its own class blocked.
c=json.loads((SRC/'generated/case_223000000.json').read_text());k=key_with_pairs(c['key'],c['key']['pairs']);t=time.monotonic();enc=Encoder(k,c['ciphertext'],[c['truth']],pin=k)
p=HERE/'generated'/'pilot.cnf';pin=enc.export(p)
with Solver(name='cd195',bootstrap_with=enc.cnf.clauses,with_proof=True) as s:
 sat=s.solve();assert not sat
 proof=['0'];pp=HERE/'generated'/'pilot.proof';pp.write_text('\n'.join(proof)+'\n');tcheck=time.monotonic();ok,why=check(enc.cnf.clauses,proof);assert ok,why
 assert not check(enc.cnf.clauses,['BAD']+proof)[0]
 receipt={'status':'UNSAT','model':pin,'proof_sha256':hashlib.sha256(pp.read_bytes()).hexdigest(),'proof_bytes':pp.stat().st_size,'proof_steps':len(proof),'check_seconds':time.monotonic()-tcheck,'checked':ok,'total_seconds':time.monotonic()-t,'purpose':'pinned true physical key plus blocked truth; not an unpinned census'}
dump('SAT_FULL_PILOT.json',receipt);dump('CHECKPOINT_SAT_FULL.json',{'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()})
