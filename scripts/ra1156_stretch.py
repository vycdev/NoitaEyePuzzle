"""Bank-free inverse-composite experiment for the return-path puzzle rotor."""
from ra1156_solver import *
from ra1156_admin import before,bounded
RETURN=CL|dict(id='RETURN_R1_NONINVOLUTIVE_ODOMETER',path='RETURN',end='NONINVOLUTIVE')

def exact(ct,pt,n=83,A=27,cap=290,fixed=None):
 from ortools.sat.python import cp_model
 start=time.monotonic();m=cp_model.CpModel()
 def var(s):return m.new_int_var(0,n-1,s)
 def perm(s):
  x=[var(s+str(i)) for i in range(n)];m.add_all_different(x);return x
 W=perm('W');H=perm('H');Q=perm('Q');J=perm('J');Z=perm('Z');m.add_inverse(W,H);m.add_inverse(Q,J)
 D=[var('d'+str(b)) for b in range(len(ct))];m.add(D[0]==0)
 # RETURN Q must be noninvolutive, precisely as the pinned class requires.
 neq=[]
 for i in range(n):
  v=var('QQ'+str(i));m.add_element(Q[i],Q,v);flag=m.new_bool_var('neq'+str(i));m.add(v!=i).only_enforce_if(flag);m.add(v==i).only_enforce_if(flag.negated());neq.append(flag)
 m.add_bool_or(neq)
 if fixed:
  for vs,xs in [(W,fixed['rotors'][0]),(Q,fixed['end']),(Z,inverse(fixed['output'])),(D,sum(fixed['initials'],[]))]:
   for v,x in zip(vs,xs):m.add(v==x)
 else:m.add(Z[ct[0][0]]==0);m.add(H[0]==0)
 vals=[];anchors={}
 for b,row in enumerate(ct):
  rr=[]
  for t,c in enumerate(row):
   s=var(f's{b}_{t}');m.add_modulo_equality(s,D[b]+t,n)
   u=var(f'u{b}_{t}');w=var(f'w{b}_{t}');r=var(f'r{b}_{t}');q=var(f'q{b}_{t}');z=var(f'z{b}_{t}');h=var(f'h{b}_{t}');v=var(f'v{b}_{t}')
   # v=R_s^-1 Q^-1 R_s Z[c], with R_s=tau^-s W tau^s.
   m.add_modulo_equality(u,Z[c]+s,n);m.add_element(u,W,w);m.add_modulo_equality(r,w-s+n,n);m.add_element(r,J,q);m.add_modulo_equality(z,q+s,n);m.add_element(z,H,h);m.add_modulo_equality(v,h-s+n,n)
   a=pt[b][t]
   if a in anchors:m.add(v==anchors[a])
   else:anchors[a]=v
   rr.append(v)
  vals.append(rr)
 m.add_all_different(list(anchors.values()))
 if fixed:
  for a,v in anchors.items():m.add(v==fixed['bank'][a])
 solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(.001,cap-(time.monotonic()-start));solver.parameters.random_seed=1156
 st=solver.solve(m);o=dict(status='UNSAT' if st==cp_model.INFEASIBLE else 'SAT' if st in [cp_model.OPTIMAL,cp_model.FEASIBLE] else 'UNKNOWN',seconds=time.monotonic()-start,branches=solver.num_branches,solver_status=solver.status_name(st),bank_eliminated=True)
 assert st!=cp_model.MODEL_INVALID,solver.response_stats()
 if o['status']=='SAT':
  bank=[-1]*A
  for a,v in anchors.items():bank[a]=solver.value(v)
  unused=iter(v for v in range(n) if v not in bank);bank=[next(unused) if v<0 else v for v in bank]
  key=dict(bank=bank,output=inverse([solver.value(v) for v in Z]),rotors=[[solver.value(v) for v in W]],end=[solver.value(v) for v in Q],initials=[[solver.value(d)] for d in D],cam=[])
  assert independent(RETURN,key,pt,n)==ct==literal(RETURN,key,pt,n);o.update(key=key,plaintext=pt,exact_reencrypts=True)
 else:
  if o['status']=='UNKNOWN':o['execution_status']='CAPPED'
 return o

def controls():
 rows=[]
 for n in [5,7,11,83]:
  A=min(n,27);rng=random.Random(1156000700+n);pt=[[rng.randrange(A) for _ in range(n+2)] for _ in range(2)];key=draw_key(RETURN,1156000800+n,n=n,A=A,bodies=2);ct=independent(RETURN,key,pt,n);H=inverse(key['rotors'][0]);Z=inverse(key['output']);J=inverse(key['end'])
  for b,row in enumerate(ct):
   for t,c in enumerate(row):
    s=(key['initials'][b][0]+t)%n;v=(H[(J[(key['rotors'][0][(Z[c]+s)%n]-s)%n]+s)%n]-s)%n;assert v==key['bank'][pt[b][t]]
  o=exact(ct,pt,n,A,cap=10,fixed=key);assert o['status']=='SAT',o;rows.append(dict(n=n,characters=sum(map(len,ct)),status='PASS',seconds=o['seconds']))
 write(R/'RETURN_CONTROLS1156.json',dict(status='PASS',rows=rows,formula='v=R_s^-1 Q^-1 R_s Z[c], R_s=tau^-s W tau^s. Equalplaintext implies equalv; original83cycle shortcut does not apply directly to RETURN.'))

def worker(kind):
 pt=read(G/'inputs/crib_0_K2.json');key=draw_key(RETURN,1156100000);ct=independent(RETURN,key,pt)
 if kind=='null':
  from ra1156_nulls import make
  ct,cert=make(ct,1156150000);assert ct is not None,cert
 write(G/f'inputs/return_{kind}_0.json',dict(ciphertext=ct,paired_forward_source=True));o=exact(ct,pt,cap=290);write(G/f'outputs/return_{kind}_0.json',o)

def run():
 before('stage2_return_stretch')
 lad=read(R/'LADDER1156.json');k2=next(r for r in lad['rungs'] if r['rung']=='K2')
 if k2['status']!='FULL_POWERED':write(R/'RETURN_STRETCH1156.json',dict(status='UNRUN_K2_NOT_POWERED'));return
 c=bounded('ra1156_stretch.py',['controls'],seconds=60);assert c['status']=='DONE',c
 rows=[]
 for kind in ['plant','null']:
  c=bounded('ra1156_stretch.py',['worker',kind],seconds=300);p=G/f'outputs/return_{kind}_0.json'
  if c['status']=='CAPPED':write(p,dict(status='UNKNOWN',execution_status='CAPPED',seconds=c['seconds']))
  else:assert c['status']=='DONE',c
  o=read(p);rows.append(dict(kind=kind,status=o['status'],seconds=o['seconds'],correct=1027 if kind=='plant' and o['status']=='SAT' else None,output=pin(p)))
 write(R/'RETURN_STRETCH1156.json',dict(status='COMPLETE',rows=rows,controls=pin(R/'RETURN_CONTROLS1156.json'),scope='One paired source/key seed full-plaintext bank-free inverse-composite fallback. No crib/R2gate or Eye return-path fit.'))
 before('stage2_return_complete');checkpoint('stage2 return inverse composite supplied plaintext stretch')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
