"""Find a legal different puzzle text, preserving C24 and >20changed cells."""
from m103_1187_solver import *
from ortools.sat.python import cp_model

def alternative(name,ct,original,seconds=300):
 start=time.monotonic();crib=[[a if t<24 else None for t,a in enumerate(row)] for row in original];sp=model_spec(name,ct,crib);M=83;T,N=table(name);S=len(T);model=cp_model.CpModel();q=[model.new_int_var(0,82,f'q{g}') for g in range(83)];model.add_all_different(q);diffs=[]
 for j,(seg,loc) in enumerate(zip(sp['segments'],sp['locations'])):
  states=[model.new_constant(0)]+[model.new_int_var(0,S-1,f's{j}_{i}') for i in range(1,len(seg)+1)]
  for i,((g,c,criba),(b,t)) in enumerate(zip(seg,loc)):
   a=model.new_int_var(0,26,f'a{j}_{i}');choices=range(27) if criba<0 else [criba]
   model.add_allowed_assignments([states[i],q[g],a,states[i+1]],[(s,sp['charts'][c][T[s][x]],x,N[s][x]) for s in range(S) for x in choices])
   d=model.new_bool_var(f'd{j}_{i}');model.add(a!=original[b][t]).only_enforce_if(d);model.add(a==original[b][t]).only_enforce_if(d.Not());diffs.append(d)
 model.add(sum(diffs)>=21);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,seconds-(time.monotonic()-start));solver.parameters.max_memory_in_mb=6000;st=solver.solve(model)
 r=dict(status='SAT' if st in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNSAT' if st==cp_model.INFEASIBLE else 'CAPPED',seconds=time.monotonic()-start,response=solver.response_stats(),criterion='>=21changedcellsandC24preserved')
 if r['status']=='SAT':
  qq=[solver.value(v) for v in q];key=dict(sigma=[qq.index(x) for x in range(83)]);pt=[]
  for b,row in enumerate(ct):
   state=0;p=[]
   for t,g in enumerate(row):
    if reset(b,t):state=0
    target=qq[g];z=target if t<49 else chart(b).index(target);aa=T[state].index(z);p.append(aa);state=N[state][aa]
   pt.append(p)
  assert physical(name,key,pt)==ct;changes=sum(a!=b for a,b in zip(sum(original,[]),sum(pt,[])));assert changes>=21 and all(x[:24]==y[:24] for x,y in zip(pt,original));r.update(key=key,plaintext=pt,changed_cells=changes,exact_reencryption=True)
 return r
if __name__=='__main__':x=read(sys.argv[1]);write(sys.argv[2],alternative(**x))
