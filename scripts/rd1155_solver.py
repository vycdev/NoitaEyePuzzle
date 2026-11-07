"""Exact puzzle rotor encoders and offset-first unknown wiring decoder."""
from rd1155_common import *
def classes():
 rows=read(ROOT/'results/famdiv3b_1153_20261106/ROTOR_COUNTGATE1153.json')['rows']
 return sorted([r for r in rows if r['status']=='INEQUALITIES_PASS' and not(r['path']=='FORWARD' and r['end']!='NONE')],key=lambda r:r['paid_bits'])
def literal(cl,key,pt,n=83,mutant=''):
 out=[];r=cl['rotors'];ri=[inverse(p) for p in key['rotors']]
 for b,row in enumerate(pt):
  s=list(key['initials'][b]);rr=[]
  for t,a in enumerate(row):
   x=key['bank'][a]
   for i in range(r):x=(key['rotors'][i][(x+s[i])%n]-(0 if mutant=='omit_exit_shift' else s[i]))%n
   x=key['end'][x]
   if cl['path']=='RETURN':
    for i in range(r-1,-1,-1):x=(ri[i][(x+s[i])%n]-s[i])%n
   c=key['output'][x];rr.append(c)
   if mutant=='disabled_stepping':continue
   if cl['stepping']=='ODOMETER':
    carry=1
    for i in range(r):
     if carry:s[i]=(s[i]+1)%n;carry=s[i]==0
   else:
    mask=key['cam'][t%n if cl['stepping']=='CAM' else c]
    s=[(v+((mask>>i)&1))%n for i,v in enumerate(s)]
  out.append(rr)
 return out
def independent(cl,key,pt,n=83):
 # Separate physical contact-list rotation, rather than the solver equation.
 out=[];r=cl['rotors']
 for b,row in enumerate(pt):
  dials=list(key['initials'][b]);rr=[]
  for t,a in enumerate(row):
   physical=[]
   for p,s in zip(key['rotors'],dials):
    contacts=p[s:]+p[:s];physical.append([(x-s)%n for x in contacts])
   x=key['bank'][a]
   for p in physical:x=p[x]
   x=key['end'][x]
   if cl['path']=='RETURN':
    for p in reversed(physical):x=p.index(x)
   c=key['output'][x];rr.append(c)
   if cl['stepping']=='ODOMETER':
    clockval=sum(s*n**i for i,s in enumerate(dials))+1;dials=[clockval//n**i%n for i in range(r)]
   else:
    mask=key['cam'][t%n if cl['stepping']=='CAM' else c];dials=[(s+bool(mask&(1<<i)))%n for i,s in enumerate(dials)]
  out.append(rr)
 return out
def draw_key(cl,seed,n=83,A=27,bodies=9):
 rng=random.Random(seed);r=cl['rotors'];end=list(range(n))
 if cl['end']!='NONE':
  end=rng.sample(range(n),n)
  while [end[end[x]] for x in range(n)]==list(range(n)):end=rng.sample(range(n),n)
 return dict(bank=rng.sample(range(n),A),output=rng.sample(range(n),n),rotors=[rng.sample(range(n),n) for _ in range(r)],end=end,initials=[[0]*r]+[[rng.randrange(n) for _ in range(r)] for b in range(bodies-1)],cam=[rng.randrange(2**r) for _ in range(n)] if cl['stepping']!='ODOMETER' else [])
def complete_partial(p):
 unused=iter(sorted(set(range(len(p)))-set(p)));return [next(unused) if x<0 else x for x in p]
def k0(ct,pt,bank,output,n=83,cap=45,enumerate_all=False):
 """W[(B[a]+d+t)%n]=(O^-1[c]+d+t)%n, exact offset enumeration."""
 start=time.monotonic();oi=inverse(output);options=[];nodes=0
 for b,(cr,pr) in enumerate(zip(ct,pt)):
  opts=[]
  for d in ([0] if b==0 else range(n)):
   w={};iv={};good=True
   for t,(c,a) in enumerate(zip(cr,pr)):
    s=(d+t)%n;u=(bank[a]+s)%n;v=(oi[c]+s)%n
    if (u in w and w[u]!=v)or(v in iv and iv[v]!=u):good=False;break
    w[u]=v;iv[v]=u
   if good:opts.append((d,w))
  options.append(opts)
 solutions=[];capped=False
 def dfs(left,w,iv,ds):
  nonlocal nodes,capped
  nodes+=1
  if time.monotonic()-start>cap:capped=True;return
  if not left:
   full=complete_partial([w.get(x,-1) for x in range(n)])
   key=dict(bank=bank,output=output,rotors=[full],end=list(range(n)),initials=[[ds[b]] for b in range(len(ct))],cam=[])
   assert independent(dict(rotors=1,path='FORWARD',stepping='ODOMETER'),key,pt,n)==ct
   solutions.append(key);return
  viable={b:[(d,q) for d,q in options[b] if all((x not in w or w[x]==y)and(y not in iv or iv[y]==x) for x,y in q.items())] for b in left}
  b=min(left,key=lambda b:len(viable[b]))
  for d,q in viable[b]:
   dfs(left-{b},w|q,iv|{y:x for x,y in q.items()},ds|{b:d})
   if capped or(solutions and not enumerate_all):return
 dfs(set(range(len(ct))),{}, {},{})
 out=dict(status='SAT' if solutions else 'UNKNOWN' if capped else 'UNSAT',seconds=time.monotonic()-start,nodes=nodes,offset_candidate_counts=list(map(len,options)),solution_count=len(solutions),exhaustive=not capped and enumerate_all)
 if solutions:out.update(key=solutions[0],plaintext=pt,literal_reencrypts=True)
 if capped:out['execution_status']='CAPPED'
 if enumerate_all:out['offset_solutions']=[sum(k['initials'],[]) for k in solutions]
 return out
class DSU:
 def __init__(self,n,mod):self.p=list(range(n));self.d=[0]*n;self.mod=mod
 def copy(self):q=DSU(len(self.p),self.mod);q.p=self.p[:];q.d=self.d[:];return q
 def find(self,x):
  v=0
  while self.p[x]!=x:v=(v+self.d[x])%self.mod;x=self.p[x]
  return x,v
 def join(self,x,y,d):
  # value[x] - value[y] = d mod n.
  a,u=self.find(x);b,v=self.find(y)
  if a==b:return (u-v-d)%self.mod==0
  self.p[a]=b;self.d[a]=(d-u+v)%self.mod;return True
 def injective(self,indices):
  seen=set()
  for x in indices:
   rv=self.find(x)
   if rv in seen:return False
   seen.add(rv)
  return True
def k1(ct,pt,bank,n=83,cap=45):
 start=time.monotonic();nodes=0;complete=None;capped=False;tested=0
 def add(q,b,d):
  for t,(c,a) in enumerate(zip(ct[b],pt[b])):
   s=(d+t)%n
   if not q.join((bank[a]+s)%n,n+c,s):return False
  return q.injective(range(n))and q.injective(range(n,2*n))
 q=DSU(2*n,n)
 if not add(q,0,0):return dict(status='UNSAT',seconds=time.monotonic()-start,nodes=0)
 def finish(q,ds):
  from ortools.sat.python import cp_model
  remaining=cap-(time.monotonic()-start)
  if remaining<=0:return None
  m=cp_model.CpModel();roots=sorted({q.find(x)[0] for x in range(2*n)})
  z={r:m.new_int_var(0,n-1,'root'+str(r)) for r in roots};vs=[]
  for x in range(2*n):
   r,d=q.find(x);v=m.new_int_var(0,n-1,'v'+str(x));m.add_modulo_equality(v,z[r]+d,n);vs.append(v)
  m.add_all_different(vs[:n]);m.add_all_different(vs[n:]);m.add(vs[0]==0)
  s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.max_time_in_seconds=remaining;s.parameters.random_seed=1155
  status=s.solve(m)
  if status==cp_model.INFEASIBLE:return False
  if status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return None
  key=dict(bank=bank,output=inverse([s.value(v) for v in vs[n:]]),rotors=[[s.value(v) for v in vs[:n]]],end=list(range(n)),initials=[[ds[b]] for b in range(len(ct))],cam=[])
  assert independent(dict(rotors=1,path='FORWARD',stepping='ODOMETER'),key,pt,n)==ct
  return key
 def dfs(q,left,ds):
  nonlocal nodes,complete,capped,tested
  nodes+=1
  if time.monotonic()-start>=cap:capped=True;return
  if not left:
   key=finish(q,ds)
   if key is None:capped=True
   elif key:complete=key
   return
  best=None
  for b in sorted(left):
   opts=[]
   for d in range(n):
    tested+=1;qq=q.copy()
    if add(qq,b,d):opts.append((d,qq))
   if not opts:return
   if best is None or len(opts)<len(best[1]):best=(b,opts)
   if len(opts)==1:break
  b,opts=best
  for d,qq in opts:
   dfs(qq,left-{b},ds|{b:d})
   if complete or capped:return
 dfs(q,set(range(1,len(ct))),{0:0})
 out=dict(status='SAT' if complete else 'UNKNOWN' if capped else 'UNSAT',seconds=time.monotonic()-start,nodes=nodes,tested_offsets=tested)
 if complete:out.update(key=complete,plaintext=pt,literal_reencrypts=True)
 if capped:out['execution_status']='CAPPED'
 return out
def exact(cl,ct,pt=None,bank=None,output=None,cap=45,n=83,A=27,equalities=(),fixed_plain=(),fixed_key=None):
 """Generic exact circuit; all unknowns explicit, one CP-SAT worker."""
 from ortools.sat.python import cp_model
 start=time.monotonic();m=cp_model.CpModel();r=cl['rotors']
 def var(name):return m.new_int_var(0,n-1,name)
 def perm(name):
  p=[var(name+str(i)) for i in range(n)];m.add_all_different(p);return p
 B=[var('B'+str(a)) for a in range(A)];m.add_all_different(B);Z=perm('Z');W=[perm('W'+str(i)) for i in range(r)];WI=[]
 if cl['path']=='RETURN':
  WI=[perm('I'+str(i)) for i in range(r)]
  for a,b in zip(W,WI):m.add_inverse(a,b)
 if bank is not None:
  for a,x in enumerate(bank):m.add(B[a]==x)
 elif fixed_key is None:m.add(B[0]==0)
 if output is not None:
  for c,x in enumerate(inverse(output)):m.add(Z[c]==x)
 elif cl['path']=='FORWARD' and fixed_key is None:m.add(W[-1][0]==0)
 Q=perm('Q') if cl['path']=='RETURN' else list(range(n))
 if cl['path']=='RETURN':
  diff=[]
  for x in range(n):
   y=var('QQ'+str(x));m.add_element(Q[x],Q,y);b=m.new_bool_var('noninv'+str(x));m.add(y!=x).only_enforce_if(b);m.add(y==x).only_enforce_if(b.negated());diff.append(b)
  m.add_bool_or(diff)
 cam=[[m.new_bool_var(f'h{j}_{i}') for i in range(r)] for j in range(n)] if cl['stepping']!='ODOMETER' else None
 plain=[];initials=[]
 def apply(x,s,p,tag):
  u=var(tag+'u');y=var(tag+'y');z=var(tag+'z');m.add_modulo_equality(u,x+s,n);m.add_element(u,p,y);m.add_modulo_equality(z,y-s+n,n);return z
 for b,row in enumerate(ct):
  s=[var(f'd{b}_{i}') for i in range(r)];initials.append(s)
  if b==0:
   for v in s:m.add(v==0)
  pp=[]
  for t,c in enumerate(row):
   a=m.new_int_var(0,A-1,f'a{b}_{t}');pp.append(a)
   if pt is not None and pt[b][t]>=0:m.add(a==pt[b][t])
   x=var(f'b{b}_{t}');m.add_element(a,B,x)
   for i in range(r):x=apply(x,s[i],W[i],f'f{b}_{t}_{i}')
   if cl['path']=='RETURN':
    y=var(f'q{b}_{t}');m.add_element(x,Q,y);x=y
    for i in range(r-1,-1,-1):x=apply(x,s[i],WI[i],f'g{b}_{t}_{i}')
   m.add(x==Z[c])
   if t+1<len(row):
    ns=[var(f's{b}_{t}_{i}') for i in range(r)]
    if cam is None:
     carry=m.new_constant(1)
     for i in range(r):
      m.add_modulo_equality(ns[i],s[i]+carry,n)
      if i+1<r:
       z=m.new_bool_var(f'carry{b}_{t}_{i}');m.add(s[i]+carry>=n).only_enforce_if(z);m.add(s[i]+carry<n).only_enforce_if(z.negated());carry=z
    else:
     flags=cam[t%n if cl['stepping']=='CAM' else c]
     for i in range(r):m.add_modulo_equality(ns[i],s[i]+flags[i],n)
    s=ns
  plain.append(pp)
 if fixed_key is not None:
  for variables,values in [(B,fixed_key['bank']),(Z,inverse(fixed_key['output']))]:
   for v,x in zip(variables,values):m.add(v==x)
  for variables,values in zip(W,fixed_key['rotors']):
   for v,x in zip(variables,values):m.add(v==x)
  for variables,values in zip(initials,fixed_key['initials']):
   for v,x in zip(variables,values):m.add(v==x)
  if cl['path']=='RETURN':
   for v,x in zip(Q,fixed_key['end']):m.add(v==x)
  if cam:
   for i,row in enumerate(cam):
    for j,v in enumerate(row):m.add(v==((fixed_key['cam'][i]>>j)&1))
 for i,s,j,t,length in equalities:
  for k in range(length):
   if s+k<len(plain[i]) and t+k<len(plain[j]):m.add(plain[i][s+k]==plain[j][t+k])
 for b,t,a in fixed_plain:m.add(plain[b][t]==a)
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-start));solver.parameters.random_seed=1155
 status=solver.solve(m);out=dict(seconds=time.monotonic()-start,solver_status=solver.status_name(status),branches=solver.num_branches,conflicts=solver.num_conflicts)
 if status==cp_model.INFEASIBLE:return out|dict(status='UNSAT')
 assert status!=cp_model.MODEL_INVALID,solver.response_stats()
 if status not in [cp_model.OPTIMAL,cp_model.FEASIBLE]:return out|dict(status='UNKNOWN',execution_status='CAPPED')
 v=solver.value;key=dict(bank=[v(x) for x in B],output=inverse([v(x) for x in Z]),rotors=[[v(x) for x in p] for p in W],end=[v(x) for x in Q] if cl['path']=='RETURN' else Q,initials=[[v(x) for x in row] for row in initials],cam=[sum(v(x)<<i for i,x in enumerate(row)) for row in cam] if cam else [])
 plain=[[v(x) for x in row] for row in plain]
 assert independent(cl,key,plain,n)==ct
 return out|dict(status='SAT',key=key,plaintext=plain,literal_reencrypts=True)
