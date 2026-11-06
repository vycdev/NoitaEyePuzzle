"""Exact design inversion for public-clock Noita puzzle rule tables.

No language, source lookup, or plaintext score enters this module.
"""
from m89_1103_common import *
from ortools.sat.python import cp_model as cp

SWITCH=[49,49,25,6,10,6,21,21,21]

def literal(params,lengths):
 n=params['n'];B=params['bank'];A=len(B);out=[]
 for b,length in enumerate(lengths):
  phase=params['phases'][b];start=params['starts'][b];late=params['late']
  q=lambda t:(t+(phase if t>=start else 0))%n
  fixed={(a+q(late))%n for a in B};route=sorted(set(range(n))-fixed,key=lambda x:((x*x+(b+1)*x)%n,x))
  tail=list(range(n))
  if params['tail'][b]:
   for j,x in enumerate(route):tail[x]=route[(j+params['tail'][b])%len(route)]
  early=params['early'][b]
  body=[]
  for t in range(length):
   row=[(a+q(t))%n for a in B]
   if t>=late:row=[tail[x] for x in row]
   if t>=start:row=[early[x] for x in row]
   body.append(row)
  out.append(body)
 return out

def build(ct,kind,n=83,A=27,starts=None,late=None,fixed=None,facts=None):
 """B Boolean ring; full injective glyph chart; exact composed charts.

 The late chart is the 1094 complement cycle with any rotation, including
 identity and all previously gated 1094/1098 rotations.
 A phase is inserted once at the specified post-fork start. C1 additionally
 has an arbitrary static body permutation whose first occupied bank avoids
 the preceding bank; it need not fix the new bank point by point.
 """
 assert kind in ['C0','C1'];late=49 if late is None else late
 m=cp.CpModel()
 starts=[m.new_int_var(x,x,f'start{b}') for b,x in enumerate(starts)] if starts is not None else [m.new_int_var(SWITCH[b],late,f'start{b}') for b in range(len(ct))]
 B=[m.new_bool_var(f'B{x}') for x in range(n)]
 m.add(sum(B)==A);m.add(B[0]==1)
 for x in range(n):m.add(B[x]+B[(x+1)%n]<=1)
 glyphs=sorted({y for row in ct for y in row});X={y:m.new_int_var(0,n-1,f'X{y}') for y in glyphs}
 m.add_all_different(list(X.values()));ph=[];tails=[];Es=[];Ps=[]
 def mod(expr,name,modulus=n):
  v=m.new_int_var(0,modulus-1,name);m.add_modulo_equality(v,expr,modulus);return v
 def lookup(arr,index,name,lo=0,hi=None):
  v=m.new_int_var(lo,n-1 if hi is None else hi,name);m.add_element(index,arr,v);return v
 for b,row in enumerate(ct):
  p=m.new_int_var(0,n-1,f'p{b}');ph.append(p)
  shift=m.new_int_var(0,n-A-1,f'tail{b}');tails.append(shift)
  if b==0:m.add(shift==0)
  # Constant phase insertion may skip ticks; enforce the no-double boundary.
  for x in range(n):
   z=mod(x+1+p,f'boundary{b}_{x}')
   bz=lookup(B,z,f'boundaryB{b}_{x}',0,1);m.add(B[x]+bz<=1)
  first=[];fixedlate=[]
  for x in range(n):
   first.append(lookup(B,mod(x-starts[b]-p+2*n,f'firstidx{b}_{x}'),f'first{b}_{x}',0,1))
   fixedlate.append(lookup(B,mod(x-late-p+2*n,f'lateidx{b}_{x}'),f'fixedlate{b}_{x}',0,1))
  # Order the complement exactly as the public quadratic 1094 rule does.
  order=sorted(range(n),key=lambda x:((x*x+(b+1)*x)%n,x));M=n-A
  route=[m.new_int_var(0,n-1,f'route{b}_{j}') for j in range(M)]
  m.add_all_different(route);prefix=0;P=[m.new_int_var(0,n-1,f'P{b}_{x}') for x in range(n)]
  for j,x in enumerate(order):
   rank=mod(prefix,f'rank{b}_{x}',M)
   at=lookup(route,rank,f'at{b}_{x}');m.add(at==x).only_enforce_if(fixedlate[x].Not())
   target=lookup(route,mod(prefix+shift,f'targetrank{b}_{x}',M),f'target{b}_{x}')
   m.add(P[x]==x).only_enforce_if(fixedlate[x])
   m.add(P[x]==target).only_enforce_if(fixedlate[x].Not())
   prefix+=1-fixedlate[x]
  Ps.append(P)
  E=[m.new_int_var(0,n-1,f'E{b}_{x}') for x in range(n)];Es.append(E);m.add_all_different(E)
  for x in range(n):
   if kind=='C0':m.add(E[x]==x)
   else:
    # A free static chart need only avoid the preceding occupied bank at
    # its insertion boundary; it need not fix any site point by point.
    before=lookup(B,mod(E[x]-starts[b]+1+2*n,f'earlyboundaryidx{b}_{x}'),f'earlyboundary{b}_{x}',0,1)
    m.add(before==0).only_enforce_if(first[x])
  present=sorted(set(row));invE={};invP={}
  for y in present:
   z=m.new_int_var(0,n-1,f'invE{b}_{y}');m.add_element(z,E,X[y]);invE[y]=z
   w=m.new_int_var(0,n-1,f'invP{b}_{y}');m.add_element(w,P,z);invP[y]=w
  for t,y in enumerate(row):
   if facts is not None and (b,t) not in facts:continue
   active=m.new_bool_var(f'active{b}_{t}');m.add(starts[b]<=t).only_enforce_if(active);m.add(starts[b]>t).only_enforce_if(active.Not())
   offset=m.new_int_var(0,n-1,f'offset{b}_{t}');m.add(offset==p).only_enforce_if(active);m.add(offset==0).only_enforce_if(active.Not())
   site=m.new_int_var(0,n-1,f'preimage{b}_{t}');m.add(site==X[y]).only_enforce_if(active.Not());m.add(site==(invP[y] if t>=late else invE[y])).only_enforce_if(active)
   idx=mod(site-t-offset+3*n,f'occidx{b}_{t}')
   v=lookup(B,idx,f'occB{b}_{t}',0,1);m.add(v==1)
 if fixed:
  for x in range(n):m.add(B[x]==int(x in fixed['bank']))
  for b in range(len(ct)):
   m.add(starts[b]==fixed['starts'][b]);m.add(ph[b]==fixed['phases'][b]);m.add(tails[b]==fixed['tail'][b])
   for x in range(n):m.add(Es[b][x]==fixed['early'][b][x])
 return m,dict(B=B,X=X,ph=ph,tails=tails,Es=Es,starts=starts,late=late,n=n,A=A)

def solve(ct,kind,cap=60,n=83,A=27,starts=None,late=None,fixed=None,facts=None,count=1):
 tick=time.monotonic();m,v=build(ct,kind,n,A,starts,late,fixed,facts);validation=m.validate();assert not validation,validation
 solver=cp.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=cap
 solver.parameters.random_seed=1103;solver.parameters.log_search_progress=False
 rows=[];status=None
 while len(rows)<count and time.monotonic()-tick<cap:
  solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-tick));s=solver.solve(m)
  status=solver.status_name(s)
  if s not in [cp.FEASIBLE,cp.OPTIMAL]:break
  params=dict(n=n,bank=[x for x in range(n) if solver.value(v['B'][x])],phases=[solver.value(x) for x in v['ph']],tail=[solver.value(x) for x in v['tails']],early=[[solver.value(x) for x in row] for row in v['Es']],starts=[solver.value(x) for x in v['starts']],late=v['late'])
  naming={y:solver.value(x) for y,x in v['X'].items()};T=literal(params,list(map(len,ct)))
  assert len(set(naming.values()))==len(naming)
  assert all(naming[y] in T[b][t] for b,row in enumerate(ct) for t,y in enumerate(row) if facts is None or (b,t) in facts)
  rows.append(dict(parameters=params,glyph_sites=naming))
  designvars=v['B']+v['ph']+v['tails']+v['starts']+[z for row in v['Es'] for z in row]
  vals=[solver.value(x) for x in designvars];m.add_forbidden_assignments(designvars,[vals])
 result='SAT' if rows else 'UNSAT' if status=='INFEASIBLE' else 'UNKNOWN'
 return dict(verdict=result,solver_status=status,seconds=time.monotonic()-tick,solutions=rows,count_lower_bound=len(rows),count_complete=status=='INFEASIBLE',cap=cap,model_variables=len(m.proto.variables),model_constraints=len(m.proto.constraints))

def fixed_tables(T,ct,n):
 """Independent frozen-table SAT encoder, including all-different naming."""
 from pysat.formula import CNF,IDPool
 from pysat.card import CardEnc,EncType
 from pysat.solvers import Solver
 pool=IDPool();c=CNF();ys=sorted(set(sum(ct,[])));dom={y:set(range(n)) for y in ys}
 for b,row in enumerate(ct):
  for t,y in enumerate(row):dom[y]&=set(T[b][t])
 for y in ys:
  lits=[pool.id((y,x)) for x in sorted(dom[y])];c.append(lits)
  c.extend(CardEnc.atmost(lits,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
 for x in range(n):
  lits=[pool.id((y,x)) for y in ys if x in dom[y]]
  c.extend(CardEnc.atmost(lits,bound=1,vpool=pool,encoding=EncType.seqcounter).clauses)
 with Solver(name='cadical195',bootstrap_with=c) as s:ok=s.solve()
 return dict(verdict='SAT' if ok else 'UNSAT',domains={str(y):sorted(v) for y,v in dom.items()},clauses=len(c.clauses))
