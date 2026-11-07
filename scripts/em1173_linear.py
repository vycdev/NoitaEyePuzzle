"""Exact Z83 crib equations; legal injective naming completions."""
from em1173_common import *
import numpy as np

def equations(spec):
 rows=[];ct=spec['ciphertext'];crib=spec.get('crib',[[] for _ in ct]);nv=110
 for j,cr in enumerate(crib):
  for t,a in enumerate(cr):
   if a is None:continue
   if t==0:
    z=[0]*(nv+1);z[27+ct[j][0]]=1;z[-1]=a;rows.append(z)
   elif cr[t-1] is not None:
    z=[0]*(nv+1);z[27+ct[j][t]]+=1;z[27+ct[j][t-1]]-=1;z[cr[t-1]]-=1;z[-1]=a;rows.append([v%83 for v in z])
 return rows

def rref(rows,nv=110):
 m=np.array(rows,dtype=np.int64).reshape((-1,nv+1));rank=0;piv=[]
 for c in range(nv):
  nz=np.flatnonzero(m[rank:,c]%83)
  if not len(nz):continue
  k=rank+int(nz[0]);m[[rank,k]]=m[[k,rank]];m[rank]=m[rank]*pow(int(m[rank,c]),-1,83)%83
  for k in range(len(m)):
   if k!=rank and m[k,c]:m[k]=(m[k]-m[k,c]*m[rank])%83
  piv.append(c);rank+=1
  if rank==len(m):break
 assert not any(not any(row[:-1]) and row[-1] for row in m)
 return m[:rank].tolist(),piv

def initialize(spec,tag,seconds=12,samples=3):
 from ortools.sat.python import cp_model as cp
 rows=equations(spec);red,piv=rref(rows);free=[i for i in range(110) if i not in piv];forced={p:red[k][-1] for k,p in enumerate(piv) if sum(v!=0 for v in red[k][:-1])==1}
 model=cp.CpModel();v=[model.NewIntVar(1,56,f'r{i}') for i in range(27)]+[model.NewIntVar(0,82,f'y{i}') for i in range(83)];model.AddAllDifferent(v[27:])
 for row in rows:
  q=model.NewIntVar(-200,200,'q');model.Add(sum(c*v[i] for i,c in enumerate(row[:-1]) if c)==row[-1]+83*q)
 rng=random.Random(spec.get('search_seed',1173000000));out=[];start=time.monotonic();statuses=[]
 for sample in range(samples):
  left=seconds-(time.monotonic()-start)
  if left<.1:break
  weights={i:rng.randrange(-100,101) for i in free};model.Maximize(sum(w*v[i] for i,w in weights.items()))
  solver=cp.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=left/(samples-sample);solver.parameters.random_seed=1173000+sample
  status=solver.Solve(model);statuses.append(solver.StatusName(status))
  if status not in (cp.FEASIBLE,cp.OPTIMAL):continue
  vec=[solver.Value(x) for x in v];assert all((sum(a*b for a,b in zip(row[:-1],vec))-row[-1])%83==0 for row in rows);out.append(vec)
 result=dict(equations=len(rows),rank=len(piv),dimension=len(free),forced={str(k):x for k,x in forced.items()},rref=red,pivots=piv,free=free,solutions=out,statuses=statuses,seconds=time.monotonic()-start,sampling='Exact modular equations and AllDifferent; randomized free-variable objective, single CP worker, samples neither uniform nor exhaustive.')
 write(G/f'outputs/{tag}.linear.json',result);return result
if __name__=='__main__':initialize(read(sys.argv[1]),sys.argv[2],float(sys.argv[3]),int(sys.argv[4]))
