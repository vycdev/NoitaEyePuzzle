"""Whole-packet LP puzzle constraints; one CP-SAT worker, no language score."""
from pp1191_common import *
from ortools.sat.python import cp_model

def solve(x,cap):
 tick=time.monotonic();m=x['model'];ct=x['ct'];n=m['n'];A=m['A'];P=m['P'];K=m.get('K',2);reset=m.get('reset',49)
 cp=cp_model.CpModel();q=[cp.new_int_var(0,n-1,f'q{g}') for g in range(n)];cp.add_all_different(q)
 h=[cp.new_int_var(0,K-1,f'h{a}') for a in range(A)]
 if x.get('sigma'):
  for i,g in enumerate(x['sigma']):cp.add(q[g]==i)
 if x.get('h'):
  for a,v in enumerate(x['h']):
   if v>=0:cp.add(h[a]==v)
 pairs=[];phases=[];letters=[]
 for b,row in enumerate(ct):
  pp=[cp.new_int_var(0,P-1,f'p{b}_{t}') for t in range(len(row))]
  aa=[cp.new_int_var(0,A-1,f'a{b}_{t}') for t in range(len(row))]
  if pp:cp.add(pp[0]==0)
  if reset<len(row):cp.add(pp[reset]==(reset-m['align'][b])%P)
  for t,g in enumerate(row):
   pair=cp.new_int_var(0,P*A-1,f'pair{b}_{t}');pairs.append(pair);cp.add(pair==pp[t]*A+aa[t])
   table=[(j*A+a,m['maps'][b][int(t>=reset)][j][a]) for j in range(P) for a in range(A) if not (x.get('over_a')==a and b==0 and t==0 and j==0)]
   cp.add_allowed_assignments([pair,q[g]],table)
   if x.get('crib') and x['crib'][b][t]>=0:cp.add(aa[t]==x['crib'][b][t])
   if t+1<len(row) and t+1!=reset:
    step=cp.new_int_var(0,K-1,f's{b}_{t}');cp.add_element(aa[t],h,step)
    cp.add_allowed_assignments([pp[t],step,pp[t+1]],[(j,v,(j+1+v)%P) for j in range(P) for v in range(K)])
  phases.append(pp);letters.append(aa)
 from pp1191_anchors import hints
 hits=hints(ct,m);flat=[v for row in letters for v in row];fav=[];seen=set()
 for hit in hits:
  for b,start in [(hit['i'],hit['s']),(hit['j'],hit['u'])]:
   for t in range(start,start+hit['n']):
    name=f'{b}_{t}'
    if name not in seen:seen.add(name);fav.append(letters[b][t])
 if fav:cp.add_decision_strategy(fav,cp_model.CHOOSE_FIRST,cp_model.SELECT_MIN_VALUE)
 solver=cp_model.CpSolver();solver.parameters.num_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tick));solver.parameters.random_seed=1191
 solver.parameters.fill_tightened_domains_in_response=True
 keys=set();last={}
 class Collector(cp_model.CpSolverSolutionCallback):
  def on_solution_callback(self):
   sig=[-1]*n
   for g in range(n):sig[self.value(q[g])]=g
   hh=[self.value(v) for v in h];keys.add(','.join(map(str,sig))+',|'+''.join(map(str,hh)))
 if x.get('enumerate'):
  solver.parameters.enumerate_all_solutions=True;status=solver.solve(cp,Collector())
 else:status=solver.solve(cp)
 stats=dict(seconds=time.monotonic()-tick,nodes=solver.num_branches,conflicts=solver.num_conflicts,cp_status=solver.status_name(status),num_workers=1,variables=len(cp.proto.variables),constraints=len(cp.proto.constraints),singleton_cells=0,singleton_scope='CP-SAT returned tightened pair domains (root/presolve domains at cap, not deepest branch).')
 tightened=solver.response_proto.tightened_variables
 stats['singleton_cells']=sum(v.name.startswith('pair') and len(v.domain)==2 and v.domain[0]==v.domain[1] for v in tightened)
 if x.get('enumerate'):
  stats.update(status='UNSAT' if status in (cp_model.OPTIMAL,cp_model.INFEASIBLE) else 'CAPPED',keysets=sorted(keys),enumeration_complete=status in (cp_model.OPTIMAL,cp_model.INFEASIBLE));return stats
 if status in (cp_model.OPTIMAL,cp_model.FEASIBLE):
  sig=[-1]*n
  for g in range(n):sig[solver.value(q[g])]=g
  hh=[solver.value(v) for v in h];pt=[[solver.value(v) for v in row] for row in letters]
  assert replay(m,pt,sig,hh)==ct
  stats.update(status='SAT',sigma=sig,h=hh,plaintext=pt,exact_reencryption=True,singleton_cells=sum(map(len,ct)))
 elif status==cp_model.INFEASIBLE:stats['status']='UNSAT'
 else:stats['status']='CAPPED'
 return stats

def first_death(x):
 tick=time.monotonic();n=sum(map(len,x['ct']));lo=0;hi=n+1;ceiling=n+1;target=min(64,n);quota=min(15,max(.05,x['seconds']/6));trace=[];last=None;totalnodes=0;status='CAPPED'
 while time.monotonic()-tick<x['seconds'] and len(trace)<128:
  cap=min(quota,x['seconds']-(time.monotonic()-tick));xx=x|dict(ct=prefix(x['ct'],target),first_death=False)
  if x.get('crib'):xx['crib']=prefix(x['crib'],target)
  z=solve(xx,max(.001,cap));trace.append(dict(horizon=target,status=z['status'],nodes=z['nodes'],singleton_cells=z['singleton_cells']));totalnodes+=z['nodes']
  if z['status']=='SAT':
   lo=max(lo,target);last=z
   if ceiling<=lo:ceiling=n+1
   if target==n:return z|dict(first_death_cell=None,solved_horizon=n,first_death_bracket=[n+1,n+1],trace=trace)
  elif z['status']=='UNSAT':hi=min(hi,target);status='UNSAT'
  else:ceiling=min(ceiling,target)
  top=min(hi,ceiling)
  if hi<=n and hi-lo<=1:break
  if top<=lo+1:target=lo+1;quota=max(.001,x['seconds']-(time.monotonic()-tick))
  elif top<=n:target=(lo+top)//2
  else:target=min(n,max(lo+1,lo*2))
 r=dict(status=status,seconds=time.monotonic()-tick,nodes=totalnodes,solved_horizon=lo,first_death_cell=hi if hi-lo==1 else None,first_death_bracket=[lo+1,hi],trace=trace,singleton_cells=z.get('singleton_cells',0))
 if last:r['prefix_witness']={k:last[k] for k in ('sigma','h','plaintext')}
 return r
if __name__=='__main__':
 x=read(sys.argv[1]);write(sys.argv[2],first_death(x) if x.get('first_death') else solve(x,x['seconds']))
