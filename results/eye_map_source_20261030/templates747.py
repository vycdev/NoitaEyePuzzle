from capacity747 import *
def make(placement):
 av=available();m=cp_model.CpModel();cover=collections.defaultdict(list);pairs=collections.defaultdict(list);vars=[]
 for (i,j),spans in av.items():
  for a,b in spans:
   for n in range(6,21):
    for t in range(a,b-n+1):
     v=m.new_bool_var(f'{i}_{j}_{t}_{n}');vars.append((v,i,j,t,n));pairs[i,j].append(n*v)
     for u in range(t,t+n+1):cover[i,u].append(v);cover[j,u].append(v)
 for v in cover.values():m.add_at_most_one(v)
 m.add(sum(n*v for v,i,j,t,n in vars)==200)
 cost=[];hint={(h['i'],h['j'],h['start'],h['length']) for h in load(P/'CAPACITY.json')['runs']}
 for pair,vv in pairs.items():
  w=(612 if pair==(0,1) else 374 if pair==(6,8) else 37) if placement=='PROPORTIONAL' else 1
  total=2244 if placement=='PROPORTIONAL' else 36
  d=m.new_int_var(0,500000,'d'+str(pair));m.add_abs_equality(d,total*sum(vv)-200*w);cost.append(d)
  m.add_hint(d,abs(total*sum(n for i,j,t,n in hint if (i,j)==pair)-200*w))
 m.minimize(sum(cost));solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=30;solver.parameters.random_seed=747000020
 # Warm start the pre-cipher feasible capacity witness.
 hint={(h['i'],h['j'],h['start'],h['length']) for h in load(P/'CAPACITY.json')['runs']}
 for v,i,j,t,n in vars:m.add_hint(v,int((i,j,t,n) in hint))
 solver.parameters.cp_model_presolve=False
 status=solver.solve(m);assert status in (cp_model.FEASIBLE,cp_model.OPTIMAL),solver.status_name(status)
 return [dict(i=i,j=j,start=t,length=n) for v,i,j,t,n in vars if solver.value(v)],dict(status=solver.status_name(status),distance=solver.objective_value,lower_bound=solver.best_objective_bound)
if __name__=='__main__':
 z={};meta={}
 for p in ('PROPORTIONAL','UNIFORM'):r,info=make(p);z[p]={'200':r};meta[p]=info
 save('PLACEMENT_TEMPLATES.json',z);save('PLACEMENT_TEMPLATE_AUDIT.json',dict(scope='Pre-cipher geometry at200; saturated closest L1 pair budgets; finite CP search, no optimality claim',fits=meta))
 x=load(P/'PROTOCOL.json');x['placement200']='Pre-cipher CP-SAT feasible template per placement, minimizes L1 deviation from proportional pair quotas subject exact total and geometry;30s one worker, no optimality claim. Saturated fixed geometry, reported separately.';save('PROTOCOL.json',x)
 print(json.dumps(meta))
