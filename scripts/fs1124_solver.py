"""One CP-SAT puzzle model with a symbolic shared step codebook.
No passage constraints or language pruning. CP callbacks deduplicate full keys.
Explicit key-nogood exhaustion runs as a second census arm.
"""
from fs1124_catalogue import *
from ortools.sat.python import cp_model
import numpy as np
@lru_cache(None)
def books_for(model,rung,n=83,A=27):
 if rung=='R0':return (steps(model,n,A),)
 if rung in ['R1','R1_16']:return catalogue(model,'ADD',n,A)[:16 if rung=='R1_16' else n-A]
 if rung=='R2':return catalogue(model,'AFFINE',n,A)
 if rung=='R3':return tuple(dict.fromkeys(catalogue(model,'AFFINE',n,A)+catalogue(model,'BANK',n,A)))
 if rung=='R4':return None
 raise ValueError(rung)
def physical_facts(ct,switch=49,n=83):
 facts={}
 for b,row in enumerate(ct):
  for t,g in enumerate(row):
   edge=(n if t==0 else row[t-1],g,-1 if t==0 else (0 if t-1<switch else b),0 if t<switch else b)
   facts.setdefault(edge,dict(id=len(facts),edge=list(edge),occurrences=[]))['occurrences'].append([b,t])
 return list(facts.values())
def inverse_charts(model,B,n):
 out=[]
 for b in range(B):
  inv=[0]*n
  for x,y in enumerate(chart(model,b,n)):inv[y]=x
  out.append(inv)
 return out
def model_cp(model,rung,ct,n=83,A=27,switch=49,facts=None,supplied=None):
 trace('build_domains_and_codebook')
 m=cp_model.CpModel();X=[m.new_int_var(0,n-1,f'X{g}') for g in range(n)];m.add_all_different(X);q=m.new_int_var(0,n-1,'q')
 books=books_for(model,rung,n,A);D=[m.new_int_var(1,n-1,f'D{a}') for a in range(A)];m.add_all_different(D)
 # R4 quotient: a source-name permutation acts freely on the distinct D entries.
 # Every orbit has exactly one increasing representative; no coordinate quotient.
 if rung=='R4':
  for a in range(A-1):m.add(D[a]<D[a+1])
 elif rung=='R0':
  for a,d in enumerate(books[0]):m.add(D[a]==d)
 elif rung in ['R1','R1_16']:
  shifts=[(d[0]-steps(model,n,A)[0])%n for d in books]
  c=m.new_int_var_from_domain(cp_model.Domain.from_values(shifts),'offset')
  for a,base in enumerate(steps(model,n,A)):m.add_modulo_equality(D[a],base+c,n)
 elif rung=='R2':
  k=m.new_int_var(1,n-1,'multiplier');c=m.new_int_var(0,n-1,'offset')
  m.add_allowed_assignments([k],[[x] for x in range(1,n) if math.gcd(x,n)==1])
  for a,base in enumerate(steps(model,n,A)):m.add_modulo_equality(D[a],base*k+c,n)
 else:
  # Table constrains all ordered codebooks jointly; no external enumeration.
  m.add_allowed_assignments(D,books)
 trace('build_pair_supports',constraints=len(m.Proto().constraints),variables=len(m.Proto().variables))
 inv=inverse_charts(model,len(ct),n);cache={}
 def coordinate(g,b):
  if g==n:return q
  if b==0:return X[g]
  if (g,b) not in cache:
   v=m.new_int_var(0,n-1,f'z{b}_{g}');m.add_element(X[g],inv[b],v);cache[g,b]=v
  return cache[g,b]
 # Cache the conjunction of every context on an unordered glyph pair.
 # This finite support table is an exact redundant constraint, including h.
 if rung in ['R0','R1_16'] and supplied is None:
  opts=books;h=m.new_int_var(0,len(opts)-1,'hidden')
  for a in range(A):m.add_element(h,[book[a] for book in opts],D[a])
  pairs={}
  for ff in (physical_facts(ct,switch,n) if facts is None else facts):
   u,v,p,c=ff['edge']
   if u==n:continue
   key=(min(u,v),max(u,v));pairs.setdefault(key,[]).append((u,v,p,c))
  arr=np.asarray(inv);grid=np.arange(n);xx=np.repeat(grid,n);yy=np.tile(grid,n)
  for (u,v),edges in pairs.items():
   rows=[]
   for hi,dd in enumerate(opts):
    valid=xx==yy if u==v else xx!=yy
    for a,b,p,c in edges:
     left=xx if a==u else yy;right=xx if b==u else yy
     valid &= np.isin((arr[c,right]-arr[p,left])%n,dd)
    inds=np.flatnonzero(valid)
    if u==v:rows.extend((int(xx[i]),hi) for i in inds)
    else:rows.extend((int(xx[i]),int(yy[i]),hi) for i in inds)
   m.add_allowed_assignments([X[u],h] if u==v else [X[u],X[v],h],rows)
 trace('build_edge_membership',constraints=len(m.Proto().constraints),variables=len(m.Proto().variables))
 # All clocks imposing the same directed chart edge are one identical fact.
 facts=physical_facts(ct,switch,n) if facts is None else facts
 for f in facts:
  u,v,p,c=f['edge'];a=coordinate(u,p);b=coordinate(v,c)
  d=m.new_int_var(1,n-1,f'e{f["id"]}');m.add_modulo_equality(d,b-a+n,n)
  if rung=='R0':m.add_linear_expression_in_domain(d,cp_model.Domain.from_values(books[0]))
  else:
   ix=m.new_int_var(0,A-1,f'a{f["id"]}');m.add_element(ix,D,d)
 if supplied:
  for g,x in enumerate(supplied['X']):m.add(X[g]==x)
  m.add(q==supplied['q'])
  for a,d in enumerate(supplied['D']):m.add(D[a]==d)
 trace('build_complete',constraints=len(m.Proto().constraints),variables=len(m.Proto().variables))
 return m,X,q,D
_LP=None
_TRACE=None
_TRACE_START=0
def trace(phase,**kw):
 if _TRACE is not None:write(_TRACE,dict(phase=phase,elapsed=time.monotonic()-_TRACE_START,**kw))
def score_text(pt,A=27):
 global _LP
 if _LP is None:_LP=np.memmap(G/'selector27.bin',dtype='<f8',mode='r')
 total=0.
 for row in pt:
  for t in range(len(row)):
   k=min(5,t+1);ix=0
   for a in row[t-k+1:t+1]:ix=A*ix+a
   total+=float(_LP[sum(A**j for j in range(1,k))+ix])
 return total
def solve(model,rung,ct,label,n=83,A=27,switch=49,cap=60,limit=2**20,score=False,facts=None,supplied=None,first=False,method="callback"):
 global _TRACE,_TRACE_START
 _TRACE=G/f'outputs/{label}.progress.json';_TRACE_START=time.monotonic()
 start=time.monotonic();m,X,q,D=model_cp(model,rung,ct,n,A,switch,facts,supplied);build=time.monotonic()-start
 trace('search',build_seconds=build,constraints=len(m.Proto().constraints),variables=len(m.Proto().variables))
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.random_seed=1124000000
 solver.parameters.enumerate_all_solutions=True;solver.parameters.max_time_in_seconds=max(.001,cap-build)
 kp=G/f'outputs/{label}.keys.jsonl';op=G/f'outputs/{label}.json'
 class Keys(cp_model.CpSolverSolutionCallback):
  def __init__(self,f):
   super().__init__();self.f=f;self.count=0;self.best=None;self.order=None;self.firstw=None;self.capped=False;self.seen=set()
  def on_solution_callback(self):
   xx=[self.value(x) for x in X];dd=[self.value(d) for d in D];reset=self.value(q);key=tuple(xx+[reset]+dd)
   # CP-SAT's exhaustive callback traverses the same finite assignment set as
   # repeated no-good blocking. Key dedup guards non-key auxiliary symmetries.
   if key in self.seen:return
   if self.count>=limit:self.capped=True;self.stop_search();return
   self.seen.add(key);sig=[0]*n
   for g,x in enumerate(xx):sig[x]=g
   pt=decode_d(model,reset,ct,sig,dd,n,switch)
   assert pt is not None and physical_literal_d(model,reset,pt,sig,dd,n,switch)==ct
   w=dict(key=reset,naming=sig,D=dd,text=pt);self.f.write(json.dumps(w,separators=(',',':'))+'\n');self.count+=1
   if self.firstw is None:self.firstw=w
   if score and rung!='R4':
    val=score_text(pt,A);cand=(-val,sum(pt,[]),reset,sig,dd)
    if self.order is None or cand<self.order:self.order=cand;self.best=dict(w,log_likelihood=val)
   if first:self.stop_search()
 with kp.open('w') as f:
  cb=Keys(f);terminal=[]
  if method=='callback':st=solver.solve(m,cb)
  elif method=='nogood':
   solver.parameters.enumerate_all_solutions=False
   while time.monotonic()-start<cap:
    solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-start))
    st=solver.solve(m);terminal.append(solver.status_name(st))
    if st==cp_model.INFEASIBLE:break
    if st not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:break
    xx=[solver.value(x) for x in X];dd=[solver.value(d) for d in D];reset=solver.value(q)
    sig=[0]*n
    for g,x in enumerate(xx):sig[x]=g
    pt=decode_d(model,reset,ct,sig,dd,n,switch)
    w=dict(key=reset,naming=sig,D=dd,text=pt)
    f.write(json.dumps(w,separators=(',',':'))+'\n');f.flush();cb.count+=1
    if cb.firstw is None:cb.firstw=w
    m.add_forbidden_assignments(X+[q]+D,[xx+[reset]+dd])
    if cb.count>=limit:cb.capped=True;break
   else:st=cp_model.UNKNOWN
  else:raise ValueError(method)
 status='SAT' if first and cb.count else 'COMPLETE' if (st in [cp_model.OPTIMAL,cp_model.INFEASIBLE] if method=='callback' else st==cp_model.INFEASIBLE) and not cb.capped else 'CAPPED'
 obj=dict(method=method,terminal_checks=terminal if method=='nogood' else [solver.status_name(st)],explicit_key_nogoods=cb.count if method=='nogood' else 0,reason=None,status=status,cp_status=solver.status_name(st),accepted_keys=cb.count,build_seconds=build,seconds=time.monotonic()-start,selected=cb.best if status=='COMPLETE' else None,first_witness=cb.firstw,all_keys=pin(kp),rung=rung,quotient='source-name permutations; sorted D' if rung=='R4' else 'none',key_cap=limit,cap=cap,substitution_selector='R4 physical census only; substitution selection unresolved unless independently completed')
 trace('finished',status=status,keys=cb.count,build_seconds=build,search_seconds=time.monotonic()-start-build);write(op,obj);call=dict(model=model,rung=rung,label=label,status=status,accepted_keys=cb.count,seconds=obj['seconds'],build_seconds=build,output=pin(op),all_keys=pin(kp))
 print('SYMBOLIC',label,status,cb.count,round(obj['seconds'],3),flush=True);return obj,call
