"""Single-clause-group relaxations of the frozen Saddle puzzle R encoder.

No source equality, mask, no-double or opening clauses occur in original R.
Those three requested deletions are exact no-ops. Relaxations are supersets,
never identity-transport replacements which could discard the planted key.
"""
from cg1226_transport_solver import *
def construct_relaxed(spec,key):
 d=spec['host'];i=d['index'];ct=spec['ct'];rung=spec['relax'];m=cp_model.CpModel();xs=[m.new_int_var(0,82,f'name{g}')for g in range(83)];m.add_all_different(xs);maps={};letters=[];states=[]
 if spec.get('sigma'):
  for x,g in enumerate(spec['sigma']):m.add(xs[g]==x)
 def names(b,segment):
  if (b,segment)not in maps:
   yy=[m.new_int_var(0,82,f'free{b}_{segment}_{g}')for g in range(83)];m.add_all_different(yy);maps[b,segment]=yy
   if spec.get('sigma'):
    for x,g in enumerate(spec['sigma']):m.add(yy[g]==x)
  return maps[b,segment]
 tr=[advance(i,s,a)for s in range(d['states'])for a in range(27)];contexts=[context(i,s)for s in range(d['states'])]
 for b,row in enumerate(ct):
  ss=m.new_int_var(0,d['states']-1,f's{b}_0');m.add(ss==0);aa=[];state_row=[]
  for t,g in enumerate(row):
   if t in (28,36):
    ss=m.new_int_var(0,d['states']-1,f'reset{b}_{t}')
    if rung!='e':m.add(ss==0)
   state_row.append(ss);a=m.new_int_var(0,26,f'a{b}_{t}');q=m.new_int_var(0,2,f'q{b}_{t}')
   if not(rung=='f'and t>=49):
    inv=[0]*83
    for z,x in enumerate(atlas_for(d,key,b,t)):inv[x]=z
    al=[z//3 if i%2==0 else z%27 for z in inv];ql=[z%3 if i%2==0 else z//27 for z in inv]
    yy=names(b,0)if rung=='a'and t>=ENTRANCES[b]else xs
    m.add_element(yy[g],al,a);m.add_element(yy[g],ql,q);m.add_element(ss,contexts,q)
    ix=m.new_int_var(0,27*d['states']-1,f'ix{b}_{t}');m.add(ix==27*ss+a);sn=m.new_int_var(0,d['states']-1,f's{b}_{t+1}');m.add_element(ix,tr,sn);ss=sn
   if 'crib'in spec:m.add(a==spec['crib'][b][t])
   aa.append(a)
  letters.append(aa);states.append(state_row)
 return m,xs,letters,maps,states

def verify(spec,key,sigma,pt,free_maps,states):
 d=spec['host'];rung=spec['relax'];count=0
 for b,row in enumerate(pt):
  expected=0
  for t,a in enumerate(row):
   if rung=='f'and t>=49:continue
   s=states[b][t]
   if t==0:assert s==0
   elif t in (28,36):
    if rung!='e':assert s==0
   else:assert s==expected
   naming=free_maps.get(str(b),sigma)if rung=='a'and t>=ENTRANCES[b]else sigma
   assert naming[emit(d,key,b,t,s,a)]==spec['ct'][b][t];expected=advance(d['index'],s,a);count+=1
 return count

def solve_relaxed(spec,cap):
 tick=time.monotonic();d=spec['host'];keys=spec.get('keys',d['orientation_keys']);attempts=[];unknown=False
 if spec['relax']in ['b','c','d']:
  o=solve(spec,cap);o['no_op_deletion']=True;return o
 for key in keys:
  remaining=cap-(time.monotonic()-tick)
  if remaining<=.05:unknown=True;break
  m,xs,aa,maps,states=construct_relaxed(spec,key);solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1226;solver.parameters.max_time_in_seconds=min(remaining,max(.1,cap/len(keys)));t=time.monotonic();st=solver.solve(m);attempts.append(dict(key=key,status=solver.status_name(st),seconds=time.monotonic()-t))
  if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
   def naming(vs):
    z=[0]*83
    for g,x in enumerate(vs):z[solver.value(x)]=g
    return z
   sigma=naming(xs);pt=[[solver.value(a)for a in row]for row in aa];free={str(b):naming(v)for(b,segment),v in maps.items()};ss=[[solver.value(s)for s in row]for row in states];cells=verify(spec,key,sigma,pt,free,ss)
   return dict(status='SAT',key=key,sigma=sigma,plaintext=pt,free_names=free,states=ss,seconds=time.monotonic()-tick,attempts=attempts,relaxed_physical_replay_cells=cells,relaxation=spec['relax'])
  if st!=cp_model.INFEASIBLE:unknown=True
 return dict(status='CAPPED'if unknown or len(attempts)!=len(keys)else'UNSAT',seconds=time.monotonic()-tick,attempts=attempts,all_orientations_complete=not unknown and len(attempts)==len(keys))
if __name__=='__main__':write(sys.argv[2],solve_relaxed(read(sys.argv[1]),float(sys.argv[3])))
