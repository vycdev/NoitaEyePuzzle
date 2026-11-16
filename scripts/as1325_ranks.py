"""Certified strict permutation-rank diagnostics for synthetic move score tables.

Murty partitions enumerate distinct legal assignments in descending score order.
Ranks beyond the frozen1000-assignment diagnostic cap are lower bounds, never
claimed to be exact. This post-answer diagnostic does not alter selected output.
"""
from as1325_run import *
import heapq

def rank(W,true,rs=None,j=None,cap=1000):
 n=len(W);A=np.asarray(W).copy()
 if rs is not None:A[np.asarray(rs),(rs[j]-1)%n]=-np.inf
 target=float(A[np.arange(n),true].sum());heap=[];serial=0;solved=0
 def insert(prefix,bans):
  nonlocal serial,solved
  k=len(prefix);cols=sorted(set(range(n))-set(prefix));B=A[k:,cols].copy()
  for r,c in bans:
   if r>=k and c in cols:B[r-k,cols.index(c)]=-np.inf
  try:tail=linear_sum_assignment(-B)[1]
  except ValueError:return
  p=prefix+tuple(cols[c]for c in tail);value=float(A[np.arange(n),p].sum())
  solved+=1;serial+=1;heapq.heappush(heap,(-value,serial,prefix,bans,p))
 insert((),frozenset());higher=0
 while heap and higher<cap:
  value,_,prefix,bans,p=heapq.heappop(heap);value=-value
  if value<=target+1e-8:return dict(rank=higher+1,exact=True,enumerated_higher=higher,assignment_subproblems=solved)
  higher+=1
  for r in range(len(prefix),n):insert(p[:r],bans|{(r,p[r])})
 if not heap or -heap[0][0]<=target+1e-8:return dict(rank=higher+1,exact=True,enumerated_higher=higher,assignment_subproblems=solved)
 return dict(rank=None,exact=False,lower_bound=higher+1,enumerated_higher=higher,assignment_subproblems=solved)

def test():
 rng=np.random.default_rng(1325888);P=np.asarray(list(itertools.permutations(range(7))));ix=np.arange(7);checks=[]
 for rep in range(10):
  W=rng.normal(size=(7,7));true=P[rng.integers(len(P))];rs=[0,1,3,5];j=rep%4
  ok=~np.any(P[:,rs]==(rs[j]-1)%7,axis=1)
  if not np.any(P[(P==true).all(axis=1)][:,rs]==(rs[j]-1)%7):pass
  else:true=P[np.flatnonzero(ok)[rng.integers(int(ok.sum()))]]
  expected=1+int(np.count_nonzero(W[ix,P[ok]].sum(axis=1)>W[ix,true].sum()+1e-8));got=rank(W,true,rs,j,6000)
  assert got['exact']and got['rank']==expected,(rep,expected,got)
  checks.append(dict(repeat=rep,rank=expected))
 return checks

def diagnose():
 clock('rank_diagnosis_before');finite=test();rows=[]
 for row in read(R/'PILOT.json')['rows']:
  tag=row['tag'];p=read(G/'inputs'/(tag+'.json'));a=read(G/'answers'/(p['answer_tag']+'.json'));z=np.load(G/'outputs'/(tag+'.soft.npz'));letters=[]
  for j in range(27):
   if not j:r=dict(rank=1,exact=True,enumerated_higher=0,assignment_subproblems=0)
   else:
    clock('rank_letter',tag=tag,letter=j)
    W=np.log(np.maximum(z['T'][j],1e-250));r=rank(W,a['key']['T'][j],p['readers'],j,1000)
   letters.append(dict(letter=j,**r))
  out=read(G/'outputs'/(tag+'.json'));warm=out['warm']['key'];true=a['key']
  meta=read(G/'outputs'/(tag+'.soft.json'))
  rows.append(dict(tag=tag,language=row['language'],law=row['law'],smoother_iterations=meta['iterations'],smoother_seconds=meta['seconds'],best_surrogate_loss=meta['best_surrogate_loss'],warm_exact_move_rows=sum(x==y for x,y in zip(warm['T'],true['T'])),warm_exact_names=sum(x==y for x,y in zip(warm['q'],true['q'])),rows=letters))
  dump('TRUE_ROW_RANKS',dict(utc=utc(),status='CHECKPOINT',tiny7_brute_checks=finite,strict_rank_rule='1+number of legal all-permutation assignments with score greater than planted by1e-8; lambda0. Letter0 isfixed. Cap1000 higher assignments; report rank>=1001 if cap reached. Post-answer diagnosis only.',plants=rows))
 dump('TRUE_ROW_RANKS',dict(utc=utc(),status='COMPLETE',tiny7_brute_checks=finite,cap=1000,plants=rows,scope='Exact ranks when explicitly marked; otherwise certified strict lower bounds. Per-entry exact column ranks also inPILOT. No effect on solver, grading or frozen settings.'))
 clock('rank_diagnosis_checkpoint')

if __name__=='__main__':diagnose()
