print("CHILD_ENTRY_753",flush=True)
import faulthandler
faulthandler.enable()
faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later()
faulthandler.register(signal.SIGALRM,all_threads=True)
signal.setitimer(signal.ITIMER_REAL,45,45)

"""Compact builds and arithmetic CNF counts, without solver allocation."""
import functools,itertools,math,time
from runtime749 import *
from adapter749 import install,module,make_case,parameters
from methods753 import compact_class,hoist
class Sink:
 def __init__(self):self.count=0
 def add_clause(self,row):self.count+=1
 def delete(self):pass

def general_source(E):
 """Exact positive support of the pinned sampler at arbitrary fork clocks.
 Build-only: same preblock source, full-support tail edits, BE overwrite order.
 """
 M=E.model;p=E.packet['params'];A=p['a'];P=E.P;V=M.new_int_var
 opens=[0]*9;k=0
 for i in range(9):
  for j in range(i+1,9):
   t=p['prefix'][k];k+=1;opens[i]=max(opens[i],t);opens[j]=max(opens[j],t)
   for s in range(t):M.add(P[i][s]==P[j][s])
   M.add(P[i][t]!=P[j][t])
 Q=[[V(0,A-1,f'q{b}_{t}') for t in range(len(row))] for b,row in enumerate(P)]
 forks={t:(g,ch) for t,g,ch in p['forks']}
 for t in range(max(opens)+1):
  base=V(0,A-1,f'base{t}');expected=[base]*9
  if t in forks:
   g,children=forks[t];vals=[V(0,A-1,f'fork{t}_{j}') for j in range(len(children))];M.add_all_different(vals)
   for ch,val in zip(children,vals):
    for b in ch:expected[b]=val
  for b in range(9):
   if t<=opens[b]:M.add(Q[b][t]==expected[b])
 current=[row.copy() for row in Q]
 for e,(t,g,ch) in enumerate(p['forks']):
  pick=[M.new_bool_var(f'pick{e}_{j}') for j in range(len(ch))];M.add_exactly_one(pick)
  tokens=[V(0,A-1,f'edit{e}_{s}') for s in range(p['block_length'])]
  for j,child in enumerate(ch):
   for b in child:
    for s,token in enumerate(tokens):
     z=V(0,A-1,f'edited{e}_{b}_{s}');M.add(z==token).only_enforce_if(pick[j]);M.add(z==current[b][t+1+s]).only_enforce_if(pick[j].Not());current[b][t+1+s]=z
 for b,row in enumerate(P):
  for t,x in enumerate(row):M.add(x==current[b][t])
 mm=p['motif_min'];tokens=[V(0,A-1,f'motif{k}') for k in range(mm)]
 for b,off in zip((1,2),p['motif_offsets']):
  start=V(opens[b]+1,len(P[b])-mm-off,f'start{b}')
  for shift in [0,off]:
   for k,token in enumerate(tokens):
    idx=V(opens[b]+1,len(P[b])-1,f'idx{b}_{shift}_{k}');M.add(idx==start+shift+k);M.add_element(idx,Q[b],token)

@functools.lru_cache(None)
def linear_good(ds,coeffs,allowed):
 # Count solutions by solving for the largest domain. All relations have <=3 vars.
 if not ds:return int(any(lo<=0<=hi for lo,hi in zip(allowed[::2],allowed[1::2])))
 solve=max(range(len(ds)),key=lambda i:len(ds[i]));others=[i for i in range(len(ds)) if i!=solve];dset=set(ds[solve]);count=0;coef=coeffs[solve]
 for vals in itertools.product(*(ds[i] for i in others)):
  total=sum(coeffs[i]*v for i,v in zip(others,vals))
  if len(allowed)==2 and allowed[0]==allowed[1]:
   diff=allowed[0]-total
   if diff%coef==0 and diff//coef in dset:count+=1
  else:
   count+=sum(any(lo<=total+coef*v<=hi for lo,hi in zip(allowed[::2],allowed[1::2])) for v in ds[solve])
 return count

def arithmetic(model):
 ds=[tuple(range(v.domain[0],v.domain[1]+1)) for v in model.proto.variables];nv=1+sum(len(d) for d in ds if len(d)>1);nc=1+sum(1+math.comb(len(d),2) for d in ds if len(d)>1)
 def values(e):
  if not e.vars:return (e.offset,)
  assert len(e.vars)==1;return tuple(e.offset+e.coeffs[0]*v for v in ds[e.vars[0]])
 def eq(x,y):
  if x.terms==y.terms and x.offset==y.offset:return 0
  dx,dy=set(values(x)),set(values(y));common=len(dx&dy)
  return len(dx^dy)+(common*(1 if not x.vars or not y.vars else 2)) if x.vars or y.vars else (0 if dx==dy else 2)
 for q in model.proto.constraints:
  if q.has_linear():
   e=q.linear;domains=tuple(ds[i] for i in e.vars);good=linear_good(domains,tuple(e.coeffs),tuple(e.domain));k=len(domains)
   if k<=2:nc+=math.prod(map(len,domains))-good
   else:
    assert k==3;nv+=good;nc+=good*sum(len(d)>1 for d in domains)+1+sum(map(len,domains))
  elif q.has_element():
   e=q.element;idx=values(e.linear_index)
   # Group identical expression-domain cases; most path elements select
   # among independent U entries with one common domain.
   if e.linear_target.vars and all(x.vars and x.vars!=e.linear_target.vars and x.coeffs==[1] and x.offset==0 for x in e.exprs) and len({ds[x.vars[0]] for x in e.exprs})==1:
    first=e.exprs[0];nc+=len(idx)*eq(first,e.linear_target)
   else:
    for v in idx:nc+=eq(e.exprs[v],e.linear_target) if 0<=v<len(e.exprs) else 1
  elif q.has_all_diff():
   es=q.all_diff.exprs
   for i,x in enumerate(es):
    for y in es[i+1:]:nc+=len(set(values(x))&set(values(y)))
  elif q.has_lin_max():
   e=q.lin_max;indices=list(dict.fromkeys(v for x in [e.target,*e.exprs] for v in x.vars));domains=[ds[i] for i in indices]
   def ev(x,row):return x.offset+sum(k*row[i] for i,k in zip(x.vars,x.coeffs))
   good=0
   # Alphabet sizes <=27; this relation is small and memoized by domains below.
   key=(tuple(domains),tuple((tuple(x.vars),tuple(x.coeffs),x.offset) for x in [e.target,*e.exprs]))
   # For the restricted-growth max, target is a fresh independent variable.
   ti=e.target.vars[0];other=[i for i in indices if i!=ti];target=set(values(e.target))
   for vals in itertools.product(*(ds[i] for i in other)):
    row=dict(zip(other,vals));good+=int(max(ev(x,row) for x in e.exprs) in target)
   if len(indices)<=2:nc+=math.prod(map(len,domains))-good
   else:nv+=good;nc+=good*sum(len(d)>1 for d in domains)+1+sum(map(len,domains))
  elif q.has_bool_and():nc+=len(q.bool_and.literals)
  elif q.has_bool_or():nc+=1
  elif q.has_exactly_one():n=len(q.exactly_one.literals);nc+=1+math.comb(n,2)
  else:raise ValueError(q.kind)
 return dict(sat_variables=nv,clauses=nc,finite_variables=len(model.proto.variables),finite_constraints=len(model.proto.constraints))

def build(N,A,m,tag,exact_emit=True):
 c=install();sat=module('sat753_count',ROOT/'generated/code/sat555.py');import direct749;direct749.install(sat)
 packet,ans,_=make_case(N,A,m,1,tag);norm,labels,h=sat.normalized(packet);K=compact_class(sat)
 t=time.monotonic();cpu=time.process_time();general=N>=23
 if general:
  E=K(norm,source=False);general_source(E)
 else:E=K(norm)
 for b,row in enumerate(norm['ciphertext']):
  for t0 in range(min(2*N+1,len(row))):E.add_emission(b,t0)
 E.model.add(E.R[0]==norm['ciphertext'][0][0])
 high=E.model.proto.variables[next(i for i,v in enumerate(E.model.proto.variables) if v.name==f'max{len(E.flat)-1}')]
 for j in range(1,A-1):
  un=E.model.new_bool_var(f'unused{j}');E.model.add(high<j).only_enforce_if(un);E.model.add(high>=j).only_enforce_if(un.Not());E.model.add(E.R[j]<E.R[j+1]).only_enforce_if(un)
 predicted=arithmetic(E.model);emitted=None
 if exact_emit:
  sat.Solver=lambda name='g4':Sink();C=sat.CNF(E.model);C.sync();emitted=dict(sat_variables=C.next,clauses=C.clauses);C.solver.delete()
  predicted['matches_emitter']=all(predicted[k]==emitted[k] for k in emitted)
 return dict(N=N,A=A,m=m,L=sum(packet['params']['lengths']),tag=tag,path_steps=E.path_steps,general_source=general,arithmetic=predicted,emitted=emitted,seconds=time.monotonic()-t,cpu=time.process_time()-cpu,input_sha256=__import__('model518').sha(packet))


def n83_arithmetic():
 c=install();sat=module('sat753_n83_arithmetic',ROOT/'generated/code/sat555.py');import direct749;direct749.install(sat)
 packet,ans,_=make_case(83,27,16,1,753330083);norm,labels,h=sat.normalized(packet);K=compact_class(sat);E=K(norm,source=False);general_source(E)
 E.model.add(E.R[0]==0);N=83;A=27
 high=E.model.proto.variables[next(i for i,v in enumerate(E.model.proto.variables) if v.name==f'max{len(E.flat)-1}')]
 for j in range(1,A-1):
  un=E.model.new_bool_var(f'unused{j}');E.model.add(high<j).only_enforce_if(un);E.model.add(high>=j).only_enforce_if(un.Not());E.model.add(E.R[j]<E.R[j+1]).only_enforce_if(un)
 initial=arithmetic(E.model);extra_steps=0;new_constant_steps=0;emissions=0
 for b,row in enumerate(norm['ciphertext']):
  last={}
  for t,v in enumerate(row):last[v]=t
  for card,t in last.items():
   old=len(E.paths.get((b,card),[card]))-1;extra_steps+=max(0,t-old)
   if old==0 and t>0:new_constant_steps+=1
  emissions+=sum((b,t) not in E.emissions for t in range(len(row)))
 B=lambda d:1+math.comb(d,2)
 vars_added=extra_steps*N*(1+2*A)
 domain_clauses=extra_steps*(B(N)+B(A*N))
 linear_clauses=extra_steps*(4*A*N+A+N+1)
 element_clauses=(extra_steps*2-new_constant_steps)*A*N*N
 read_clauses=emissions*2*A*N
 return dict(N=N,A=A,m=16,L=1027,tag=753330083,path_steps=E.path_steps+extra_steps,initial=initial,added_steps=extra_steps,new_constant_steps=new_constant_steps,added_emissions=emissions,arithmetic=dict(sat_variables=initial['sat_variables']+vars_added,clauses=initial['clauses']+domain_clauses+linear_clauses+element_clauses+read_clauses),domain_clauses_added=domain_clauses,formula='per added path step: N(1+2A) SAT variables; B(N)+B(AN)+4AN+A+N+1+2AN^2 clauses; first step for a previously untracked card saves AN^2; each added read costs2AN; B(d)=1+d(d-1)/2',emitter_domain_limit=999,required_path_index_domain=A*N,could_current_emitter_write=False,synthetic_input_sha256=__import__('model518').sha(packet))

def main():
 clock('M3_counts_before');rows=[n83_arithmetic()];save('M3_COUNTS.json',dict(rows=rows,status='RUNNING',N83_arithmetic_only=True));__import__('timer_audit753').audit()
 for N,A,m in [(11,4,2),(13,4,3),(17,6,3),(23,7,4)]:
  clock('M3_count_case_before');r=build(N,A,m,753330000+N,False);rows.append(r);save('M3_COUNTS.json',dict(rows=rows,status='RUNNING'));clock('M3_count_case_checkpoint')
 calibration=build(11,4,2,753330011,True);base=next(r for r in rows if r['N']==11);assert base['arithmetic']['sat_variables']==calibration['arithmetic']['sat_variables'] and base['arithmetic']['clauses']==calibration['arithmetic']['clauses'];base['emitted']=calibration['emitted'];base['arithmetic']['matches_emitter']=calibration['arithmetic']['matches_emitter'];save('M3_COUNT_CALIBRATION.json',calibration)
 save('M3_COUNTS.json',dict(rows=rows,status='DONE',N83_arithmetic_only=True,checkpoint=clock('M3_counts_checkpoint')))
if __name__=='__main__':main()
