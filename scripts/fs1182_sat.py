"""Exact CDCL companion to native Hall/MRV propagation for the puzzle tables.

One-hot states and bijective inverse names; deterministic transition clauses
encode every admitted source letter. No text source or language objective.
"""
from fs1182_solver import *
from pysat.solvers import Cadical195

def sat_native(sp,seconds,tag):
 start=time.monotonic();M,A,S=sp['M'],sp['A'],len(sp['T']);nv=0;clauses=[]
 def var():
  nonlocal nv
  nv+=1;return nv
 def exactly(xs):
  clauses.append(xs)
  if len(xs)<2:return
  # Sinz sequential at-most-one; auxiliaries have no puzzle meaning.
  aux=[var() for _ in range(len(xs)-1)]
  clauses.append([-xs[0],aux[0]])
  for i in range(1,len(xs)-1):clauses.extend([[-xs[i],aux[i]],[-aux[i-1],aux[i]],[-xs[i],-aux[i-1]]])
  clauses.append([-xs[-1],-aux[-1]])
 q=[[var() for x in range(M)] for g in range(M)]
 for row in q:exactly(row)
 if sp.get('inject',True):
  for x in range(M):exactly([q[g][x] for g in range(M)])
 for g,d in enumerate(sp.get('domains',[(1<<M)-1]*M)):
  for x in range(M):
   if not (d>>x)&1:clauses.append([-q[g][x]])
 allstates=[]
 for segment in sp['segments']:
  states=[]
  for i in range(len(segment)):
   if i==0:states.append([0]*S);states[-1][0]=-1
   else:
    v=[var() for _ in range(S)];states.append(v);exactly(v)
  allstates.append(states)
  for i,(g,c,crib) in enumerate(segment):
   nxt=states[i+1] if i+1<len(states) else None
   for s,sv in enumerate(states[i]):
    if sv==0:continue
    antecedent=[] if sv==-1 else [-sv]
    choices=range(A) if crib<0 else [crib]
    clauses.append(antecedent+[q[g][sp['charts'][c][sp['T'][s][a]]] for a in choices])
    if nxt is not None:
     for a in choices:
      x=sp['charts'][c][sp['T'][s][a]];ns=nxt[sp['N'][s][a]]
      clauses.append(antecedent+[-q[g][x],ns])
   if time.monotonic()-start>=seconds:return dict(status='CAPPED',phase='CNF',seconds=time.monotonic()-start,clauses=len(clauses),variables=nv)
 encoded=time.monotonic()-start
 with Cadical195(bootstrap_with=clauses) as solver:
  ans=None;rounds=0
  while time.monotonic()-start<seconds:
   solver.conf_budget(2000);ans=solver.solve_limited();rounds+=1
   if ans is not None:break
  r=dict(status='SAT' if ans is True else 'UNSAT' if ans is False else 'CAPPED',seconds=time.monotonic()-start,encoding_seconds=encoded,clauses=len(clauses),variables=nv,rounds=rounds,backend='CaDiCaL195',stats=solver.accum_stats())
  if ans:
   positives=set(v for v in solver.get_model() if v>0);qq=[next(x for x in range(M) if q[g][x] in positives) for g in range(M)];texts=[]
   for seg in sp['segments']:
    st=0;text=[]
    for g,c,crib in seg:
     choices=[a for a in range(A) if (crib<0 or a==crib) and sp['charts'][c][sp['T'][st][a]]==qq[g]];assert len(choices)==1;a=choices[0];text.append(a);st=sp['N'][st][a]
    texts.append(text)
   if sp.get('inject',True):assert sorted(qq)==list(range(M))
   r.update(q=qq,segments=texts,physical_checked=True)
 return r

if __name__=='__main__':
 spec=read(sys.argv[1]);r=sat_native(spec['native_spec'],spec['seconds'],spec['tag']);write(sys.argv[2],r)
