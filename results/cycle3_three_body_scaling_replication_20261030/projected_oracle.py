#!/usr/bin/env python3
import itertools,json,time
from pathlib import Path
import encoder,independent
R=Path(__file__).resolve().parent
src=(R/'encoder.py').read_text()
needle=' status=sol.solve()\n'
replacement=''' keys=[]
 while sol.solve():
  m=set(v for v in sol.get_model() if v>0)
  pos=[next(x for x in range(n) if initial[c][x] in m) for c in range(n)]
  choices=[next(j for j in range(len(rows)) if var('a',a,j) in m) for a,rows in enumerate(ls)]
  keys.append({'deck':inverse(pos),'actions':[ls[a][j] for a,j in enumerate(choices)]})
  sol.add_clause([-initial[c][pos[c]] for c in range(n)]+[-var('a',a,j) for a,j in enumerate(choices)])
 sol.delete();return keys
'''
assert src.count(needle)==1
ns={'__name__':'toy_projection'};exec(compile(src.replace(needle,replacement),str(R/'encoder.py'),'exec'),ns)
def canonical(k):return tuple(k['deck'])+tuple(tuple(t) for t in k['actions'])
n=4;reads=[0,2];p={'n':4,'reads':reads,'shuffle':[1,2,3,0],'words':[[0,1],[1,0]]};acts=[independent.legal_actions(n,reads,a) for a in range(2)];fibers={};t=time.monotonic()
for deck in itertools.permutations(range(n)):
 for actions in itertools.product(*acts):
  k={'deck':list(deck),'actions':list(actions)};c=tuple(sum(independent.scatter(p,k,False),[]));fibers.setdefault(c,set()).add(canonical(k))
for c in itertools.product(range(n),repeat=4):
 p['cipher']=[list(c[:2]),list(c[2:])];keys=ns['_solve'](p,5);actual=set()
 for k in keys:independent.scatter(p,k);actual.add(canonical(k))
 assert len(actual)==len(keys) and actual==fibers.get(c,set())
(R/'PROJECTED_ORACLE.json').write_text(json.dumps({'keys':sum(map(len,fibers.values())),'fibers':256,'nonempty':len(fibers),'complete_projected_sets':'MATCH','seconds':time.monotonic()-t},indent=2)+'\n')
