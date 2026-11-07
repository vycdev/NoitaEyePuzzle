"""Fixed-naming successor-table companion with exact learned-clause completion.

The general consumer remains chronological. Once every glyph coordinate is
supplied, each observed delta is a finite successor constraint; this companion
uses a one-thread SAT engine to complete exactly that same table. No language
score or answer is available to the engine. The external libproc child budget
is authoritative; interrupted calls remain CAPPED.
"""
from zs1167_solver import *
from pysat.solvers import Solver
from pysat.card import CardEnc,EncType

def solve(spec,enumerate_keys=False):
 tick=time.monotonic();n=spec.get('n',83);A=spec.get('A',27);ct=spec['ciphertext'];B=bank(n,A);reset=spec['supplied_naming'];coord=[0]*n
 for x,g in enumerate(reset):coord[g]=x
 mutant=spec.get('mutant',False);opts=[[(-B[a])%n] if mutant else [e for e in range(n) if -e%n not in B] for a in range(A)];top=0
 def new():
  nonlocal top;top+=1;return top
 ev=[{e:new() for e in row} for row in opts];av=[[[new() for _ in range(A)] for g in row] for row in ct];clauses=[]
 def exactly(vs):
  nonlocal top
  clauses.append(vs);c=CardEnc.atmost(vs,bound=1,top_id=top,encoding=EncType.seqcounter);top=c.nv;clauses.extend(c.clauses)
 for row in ev:exactly(list(row.values()))
 for body in av:
  for row in body:exactly(row)
 if spec.get('supplied_shifts'):
  for a,d in enumerate(spec['supplied_shifts']):
   e=(d-B[a])%n;clauses.append([ev[a][e]] if e in ev[a] else [])
 crib=spec.get('crib',[[] for _ in ct])
 for b,row in enumerate(ct):
  if row:
   site=coord[row[0]];a=B.index(site) if site in B else None;clauses.append([av[b][0][a]] if a is not None else [])
  for t,a in enumerate(crib[b][:len(row)]):
   if a is not None:clauses.append([av[b][t][a]])
  for t,(g,h) in enumerate(zip(row,row[1:])):
   delta=(coord[h]-coord[g])%n
   for a in range(A):
    supported=[]
    for nxt in range(A):
     e=(delta-B[nxt])%n
     if e not in ev[a]:continue
     v=ev[a][e];supported.append(v);clauses.append([-av[b][t][a],-v,av[b][t+1][nxt]]);clauses.append([-av[b][t][a],-av[b][t+1][nxt],v])
    clauses.append([-av[b][t][a],*supported])
 print('SUCCESSOR_SAT',json.dumps(dict(variables=top,clauses=len(clauses),construction_seconds=time.monotonic()-tick)),flush=True)
 keys=[];found=None
 with Solver(name='cadical195',bootstrap_with=clauses) as solver:
  solver.configure({'seed':1167000011})
  while solver.solve():
   vals={v for v in solver.get_model() if v>0};ee=[next(e for e,v in row.items() if v in vals) for row in ev];pt=[[next(a for a,v in enumerate(row) if v in vals) for row in body] for body in av];found=dict(coord=coord,bank=B,e=ee,plaintext=pt)
   keys.append(coord+[(B[a]+ee[a])%n for a in range(A)]+B)
   if not enumerate_keys:break
   solver.add_clause([-ev[a][ee[a]] for a in range(A)])
  stats=solver.accum_stats()
 out=dict(status='COMPLETE' if enumerate_keys else 'SAT' if found else 'UNSAT',seconds=time.monotonic()-tick,nodes=stats.get('decisions',0),conflicts=stats.get('conflicts',0),backend='Exactfixed-namingsuccessorSAT,cadical195,oneworker',key_rows=keys if enumerate_keys else [])
 if found:out.update(found)
 return out
if __name__=='__main__':
 spec=read(sys.argv[1]);assert spec.get('model','M1')=='M1';write(G/f'outputs/{sys.argv[2]}.raw.json',solve(spec))
