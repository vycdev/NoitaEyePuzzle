#!/usr/bin/env python3
import itertools,json,datetime
from model235 import actions,key_with_pairs,replay,canonical,HERE
from cp275 import run
from sat235 import Encoder
from pysat.solvers import Solver
out=[]
for n in (3,4,5):
 k={'n':n,'a':2,'m':2,'deck':list(range(n)),'S':list(range(1,n))+[0],'read':[0,1]}; dom=[actions(n,k['S'],k['read'],i) for i in range(2)]; groups={}; recipes=0
 for a,b in itertools.product(*dom):
  key=key_with_pairs(k,[a[1],b[1]])
  for f in itertools.product(range(2),repeat=4):
   rows=[list(f[:2]),list(f[2:])];ct=replay(key,rows);groups.setdefault(tuple(map(tuple,ct)),set()).add(canonical(rows));recipes+=1
 selected=[]
 for multi in (False,True):selected += [ct for ct in sorted(groups) if (len(groups[ct])>1)==multi][:2]
 for ct in dict.fromkeys(selected):
  ct=list(map(list,ct));expected=groups[tuple(map(tuple,ct))];found=[]
  for backend in ('cp','sat'):
   rows_seen=[]
   while True:
    if backend=='cp':
     r=run(k,ct,rows_seen,seconds=15)
     if r['status']=='INFEASIBLE':break
     assert r['status'] in ('OPTIMAL','FEASIBLE'),r; rows=r['plaintext']
    else:
     e=Encoder(k,ct,rows_seen)
     with Solver(name='cd195',bootstrap_with=e.cnf.clauses) as s:
      if not s.solve():break
      _,rows=e.decode(s.get_model())
    assert canonical(rows) not in [canonical(x) for x in rows_seen];rows_seen.append(rows)
   assert {canonical(x) for x in rows_seen}==expected
   found.append(len(rows_seen))
  out.append({'n':n,'ct':ct,'classes':len(expected),'cp':found[0],'sat':found[1],'physical_action_pairs':len(dom[0])*len(dom[1]),'enumerated_key_texts':recipes})
# identity deck, readers [0,1], first ciphertext card 1 forces label 1.
k={'n':3,'a':2,'deck':[0,1,2],'S':[1,2,0],'read':[0,1]};d=[actions(3,k['S'],k['read'],i) for i in range(2)];key=key_with_pairs(k,[d[0][0][1],d[1][0][1]]);assert replay(key,[[1]])==[[1]] and replay(key,[[0]])==[[0]]
r={'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'exhaustive':out,'symmetry_counterexample':{'n':3,'deck':[0,1,2],'read':[0,1],'ciphertext':[[1]],'feasible_plaintext':[[1]],'renamed_plaintext':[[0]],'reason':'first emission is initial deck at the fixed reader; 1 is forced, 0 emits 0','lex_first_occurrence_zero_preserves_class':False}}
(HERE/'TINY275.json').write_text(json.dumps(r,indent=2,sort_keys=True)+'\n')
