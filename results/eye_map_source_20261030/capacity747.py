from source747 import *
from ortools.sat.python import cp_model
def capacity(variant='FULL'):
 es=variant_edges(variant);av=available(es);model_cp=cp_model.CpModel();terms=[];cover=collections.defaultdict(list);vars=[]
 for (i,j),spans in av.items():
  for a,b in spans:
   for n in range(6,21):
    for t in range(a,b-n+1):
     v=model_cp.new_bool_var(f'{i}_{j}_{t}_{n}');vars.append((v,i,j,t,n));terms.append(n*v)
     for u in range(t,t+n+1):cover[i,u].append(v);cover[j,u].append(v)
 for vv in cover.values():model_cp.add_at_most_one(vv)
 model_cp.maximize(sum(terms));solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=45;solver.parameters.random_seed=747000001
 status=solver.solve(model_cp);best=round(solver.objective_value);upper=math.floor(solver.best_objective_bound+1e-8)
 out=dict(status=solver.status_name(status),variant=variant,variables=len(vars),maximum=best,upper=upper,proved=best==upper,runs=[dict(i=i,j=j,start=t,length=n) for v,i,j,t,n in vars if solver.value(v)])
 return out
if __name__=='__main__':
 clock('stage1_capacity_before');z=capacity();save('CAPACITY.json',z);clock('stage1_capacity_checkpoint');print(json.dumps(z))
