"""Exact CP-SAT public-prefix wiring; no lazy windows or deck variables."""
from common742 import *
from ortools.sat.python import cp_model

def compile_model(q,deadline=float('inf')):
 t=time.monotonic();m,rr=reduced(q,deadline);N=m['N'];A=m['A'];acts=actions(q);model=cp_model.CpModel()
 if rr['unsat']:
  model.add_bool_or([]);return model,{'reducer':rr,'variables':0,'constraints':1,'compile_seconds':time.monotonic()-t}
 # Deduplicate identical public actions. Group membership predicates share wiring.
 us=[];tk=[]
 for k in m['tokens']:
  u=tuple(acts[k//2][k%2])
  if u not in us:us.append(u)
  tk.append((k,us.index(u)))
 bits=[model.new_bool_var('b'+str(a)) for a in range(A)]
 for a in range(min(3,A)):model.add(bits[a]==0)
 if 'pins' in q:
  for a,b in enumerate(q['pins']['bits']):model.add(bits[a]==b)
 letters=[];groups=[];states=[];emissions=[]
 root=[model.new_constant(x) for x in range(N)]
 for n,dom in enumerate(m['dom']):
  if n%32==0 and time.monotonic()>deadline:raise TimeoutError('CP compile cap')
  letter=model.new_int_var(0,A-1,'a'+str(n));bit=model.new_bool_var('v'+str(n));token=model.new_int_var_from_domain(cp_model.Domain.from_values(sorted(dom)),'t'+str(n));group=model.new_int_var(0,len(us)-1,'g'+str(n))
  model.add_element(letter,bits,bit);model.add(token==2*letter+bit);model.add_allowed_assignments([token,group],tk)
  letters.append(letter);groups.append(group)
  # model736 numbers edges in parent-before-child order; reconstruct parent once.
  states.append([model.new_int_var(0,N-1,'p%d_%d'%(n,x)) for x in range(N)])
  emissions.append(model.new_int_var(0,N-1,'z'+str(n)))
 parents={}
 for path in m['paths']:
  for i,n in enumerate(path):parents[n]=-1 if i==0 else path[i-1]
 for n,state in enumerate(states):
  prev=root if parents[n]<0 else states[parents[n]];group=groups[n];preds={}
  def membership(gs):
   gs=tuple(gs)
   if len(gs)==len(us):return None
   if gs not in preds:
    b=model.new_bool_var('map%d_%d'%(n,len(preds)))
    model.add_allowed_assignments([group,b],[(g,int(g in gs)) for g in range(len(us))]);preds[gs]=b
   return preds[gs]
  for x in range(N):
   by={}
   for g,u in enumerate(us):by.setdefault(u[x],[]).append(g)
   for y,gs in by.items():
    b=membership(gs);c=model.add(state[x]==prev[y])
    if b is not None:c.only_enforce_if(b)
  reader=model.new_int_var(0,2*(A-1),'r'+str(n));model.add(reader==2*letters[n]);model.add_element(reader,prev,emissions[n])
 for sib in m['siblings']:
  if len(sib)>1:model.add_all_different([letters[n] for n in sib])
 pairs=set((p[0],p[-1],e) for p,e in m['pairs'])
 for i,j,e in pairs:
  if e:model.add(emissions[i]==emissions[j])
  else:model.add(emissions[i]!=emissions[j])
 proto=model.proto
 return model,{'reducer':rr,'variables':len(proto.variables),'constraints':len(proto.constraints),'clauses':None,'tree_nodes':len(states),'pairs':len(pairs),'action_groups':len(us),'compile_seconds':time.monotonic()-t,'model_sha256':hashlib.sha256(str(proto).encode()).hexdigest()}
def solve(q,cap):
 t=time.monotonic();model,z=compile_model(q,t+cap);s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=742000001;s.parameters.max_time_in_seconds=max(.001,t+cap-time.monotonic())
 r=s.solve(model);z.update(status='UNSAT' if r==cp_model.INFEASIBLE else 'SAT' if r in (cp_model.OPTIMAL,cp_model.FEASIBLE) else 'UNKNOWN',seconds=time.monotonic()-t,solver_seconds=s.wall_time,assignment_returned=False,encoder='CP-SAT compiled')
 return z
if __name__=='__main__':
 try:z=solve(read(sys.argv[1]),float(sys.argv[3]))
 except TimeoutError as e:z={'status':'UNKNOWN','reason':str(e),'assignment_returned':False}
 save(sys.argv[2],z)
