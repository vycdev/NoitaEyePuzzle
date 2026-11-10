"""Sufficient common-H construction with variable padded cycle lengths.
Known arrow components are kept on separate H cycles. Failure is UNKNOWN.
"""
from cr1257_sat import *
import cr1257_exact as ex
from ortools.sat.python import cp_model

def construct(maps,hint=None,cap=30):
 fs=ex.canonical(maps);pr=ex.abelian_propagate(fs,83);assert pr['status']!='INFEASIBLE';forced=pr['maps'];d=DSU(83);used=set()
 for f in forced:
  for x,y in f.items():d.union(x,y);used.update((x,y))
 groups=collections.defaultdict(list)
 for x in range(83):groups[d.find(x)].append(x)
 groups=sorted([g for g in groups.values()if len(g)>1],key=lambda g:-len(g));free=[x for x in range(83)if x not in used];m=cp_model.CpModel();lengths=[];positions=[];maxe=ex.landau(83)-1;ee=[m.new_int_var(0,maxe,f'e{k}')for k in range(len(forced))]
 for c,g in enumerate(groups):
  length=m.new_int_var(len(g),len(g)+len(free),f'L{c}');lengths.append(length);pos={x:m.new_int_var(0,len(g)+len(free)-1,f'p{x}')for x in g};positions.append(pos);m.add(pos[g[0]]==0);m.add_all_different(list(pos.values()))
  for p in pos.values():m.add(p<length)
  for k,f in enumerate(forced):
   for x,y in f.items():
    if x not in pos:continue
    v=m.new_int_var(-83,maxe+83,f'v{k}_{x}');m.add(v==ee[k]+pos[x]-pos[y]);m.add_modulo_equality(0,v,length)
  if hint:m.add_hint(length,hint[c]['orbit_length'])
 m.add(sum(lengths)<=sum(map(len,groups))+len(free));solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap;solver.parameters.random_seed=1257;code=solver.solve(m)
 if code not in (cp_model.FEASIBLE,cp_model.OPTIMAL):return dict(status='UNKNOWN',restricted_model_status=solver.status_name(code),solver_seconds=solver.wall_time,branches=solver.num_branches,scope='Failure does not exclude H cycles that merge currently disconnected known arrow components.')
 h=list(range(83));shape=[]
 for g,lv,pos in zip(groups,lengths,positions):
  length=solver.value(lv);orb=[None]*length
  for x,p in pos.items():orb[solver.value(p)]=x
  for k in range(length):
   if orb[k]is None:orb[k]=free.pop(0)
  for k,x in enumerate(orb):h[x]=orb[(k+1)%length]
  shape.append(length)
 exps=[solver.value(e)for e in ee];assert ex.extends([power(h,e)for e in exps],fs,83)
 return dict(status='FEASIBLE',method='verified_variable_padded_component_cycles',H=h,exponents=exps,cycle_type=ex.shape(dict(enumerate(h)))['cycle_lengths'],H_order=ex.order(h),solver_seconds=solver.wall_time,branches=solver.num_branches)

def run():
 clock('joint_cyclic_before');rows=[]
 for tag in ('S3','U'):
  fit=read(G/f'eye_final_{tag}_comm_True.json');b=read(G/f'padded_extension_{tag}_True.json');r=construct(fit['maps'],b.get('components'),30);write(G/f'joint_cyclic_{tag}_True.json',r);rows.append(dict(tag=tag,result={k:v for k,v in r.items()if k not in ('H','exponents')}));dump('JOINT_CYCLIC',dict(rows=rows));print(tag,rows[-1]['result'],flush=True);clock('joint_cyclic_checkpoint',tag=tag,status=r['status'])
 clock('joint_cyclic_complete')
if __name__=='__main__':run()
