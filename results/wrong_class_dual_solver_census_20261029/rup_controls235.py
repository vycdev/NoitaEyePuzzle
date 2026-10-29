#!/usr/bin/env python3
import json,subprocess,time,datetime,hashlib
from pathlib import Path
from pysat.solvers import Solver
from model235 import HERE
from sat235 import Encoder
from proof235 import check
g=HERE/'generated';binary=g/'rup235';tests=[]
def test(name,clauses,proof,expected):
 p=g/(name+'.cnf');q=g/(name+'.proof');n=max(abs(x) for c in clauses for x in c);p.write_text(f'p cnf {n} {len(clauses)}\n'+''.join(' '.join(map(str,c))+' 0\n' for c in clauses));q.write_text('\n'.join(proof)+'\n');z=subprocess.run([str(binary),str(p),str(q)],capture_output=True,text=True,timeout=10);assert (z.returncode==0)==expected,(name,z.returncode,z.stdout,z.stderr);tests.append({'fixture':name,'expected':expected,'accepted':z.returncode==0})
test('rup_unsat',[[1],[-1]],['0'],True)
test('rup_falsezero',[[1,2]],['0'],False)
test('rup_invalidstep',[[1,2],[-1,2]],['-2 0','0'],False)
test('rup_truncated',[[1],[-1]],[],False)
test('rup_syntax',[[1],[-1]],['x 0'],False)
k={'n':4,'a':2,'m':2,'deck':[0,1,2,3],'S':[1,2,3,0],'read':[0,1]};ct=[[0,1],[0,2]];blocked=[]
for iteration in range(3):
 e=Encoder(k,ct,blocked)
 with Solver(name='cd195',bootstrap_with=e.cnf.clauses,with_proof=True) as s:
  if s.solve():_,rows=e.decode(s.get_model());blocked.append(rows)
  else:
   proof=s.get_proof()+['0'];assert check(e.cnf.clauses,proof)[0];test('rup_tiny_projected',e.cnf.clauses,proof,True);test('rup_tiny_corrupt',e.cnf.clauses,['999999 0']+proof,False);break
assert len(blocked)==2
out={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'binary_sha256':hashlib.sha256(binary.read_bytes()).hexdigest(),'source_sha256':hashlib.sha256((HERE/'rup235.cpp').read_bytes()).hexdigest(),'tests':tests,'note':'Supplemental checker built after original checker timed out; the frozen formula, solver, proof and 60-second check budget are unchanged.'}
(HERE/'RUP_CHECKER_CONTROLS.json').write_text(json.dumps(out,indent=2)+'\n')
