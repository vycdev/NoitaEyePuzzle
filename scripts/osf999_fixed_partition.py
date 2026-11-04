"""Unknown public-state map search at a HARD state-count bound for plants."""
from osf999_common import *
from osf999_laws import successors,capacity
def partition(ct,A,r,seed,cap=20):
 from ortools.sat.python import cp_model
 begin=time.monotonic();succ=successors(ct)
 if any(len(z)>A for z in succ):return dict(status='NO_FINITE_R',seconds=time.monotonic()-begin)
 cp=cp_model.CpModel();x=[[cp.new_bool_var(f'x{i}_{j}')for j in range(r)]for i in range(83)];y=[[cp.new_bool_var(f'y{j}_{c}')for c in range(83)]for j in range(r)]
 for i in range(83):
  cp.add_exactly_one(x[i])
  for j in range(r):
   if j>i:cp.add(x[i][j]==0)
   elif j:cp.add(x[i][j]<=sum(x[k][j-1]for k in range(i)))
   for c in succ[i]:cp.add(x[i][j]<=y[j][c])
 cp.add(x[0][0]==1)
 for j in range(r):cp.add(sum(y[j])<=A)
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=2;solver.parameters.max_time_in_seconds=max(.1,cap-(time.monotonic()-begin));solver.parameters.random_seed=seed
 st=solver.solve(cp);out=dict(status=solver.status_name(st),seconds=time.monotonic()-begin,r_bound=r)
 if st in[cp_model.OPTIMAL,cp_model.FEASIBLE]:
  mp=[next(j for j in range(r)if solver.value(x[i][j]))for i in range(83)];m=dict(id='RECOVERED_FREE',kind='free',r=r,k=1,reset=True,map=mp);assert capacity(ct,m,A)['label']=='CAPACITY_HOLDS';out.update(partition=mp,states_used=len(set(mp)))
 return out
