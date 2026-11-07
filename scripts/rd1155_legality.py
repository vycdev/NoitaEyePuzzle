"""Owned selected-emission relaxation for exact rotor legality; no import of Eye data."""
from rd1155_solver import *

def exact(cl,ct,pt=None,bank=None,output=None,cap=45,n=83,A=27,equalities=(),fixed_plain=(),fixed_key=None,observed=None):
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
   if observed is None or (b,t) in observed:m.add(x==Z[c])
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
 replay=independent(cl,key,plain,n)
 assert all(replay[b][t]==c for b,row in enumerate(ct) for t,c in enumerate(row) if observed is None or (b,t) in observed)
 return out|dict(status='SAT',key=key,plaintext=plain,literal_reencrypts=observed is None,selected_emissions_reencrypt=True,full_reencrypts=replay==ct)
