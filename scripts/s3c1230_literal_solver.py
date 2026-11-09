"""Exact CP-SAT fallback for the frozen image-atlas puzzle hosts.

The inverse naming is one83-variable all-different permutation. Each cell
channels that inverse name through the public inverse atlas into a letter and
context. Exact finite-state transitions connect cells. No corpus is supplied.
"""
from s3c1230_base_root import *
from ortools.sat.python import cp_model
def construct(spec,key):
 d=spec['host'];i=d['index'];ct=spec['ct'];m=cp_model.CpModel();rr,dom=keyroot(d,key,ct)
 if rr['status']=='REJECTS':return None,rr
 xs=[]
 for g in range(83):
  bits=dom.get(g,FULL);vs=[x for x in range(83) if bits>>x&1];xs.append(m.new_int_var_from_domain(cp_model.Domain.from_values(vs),f'name{g}'))
 m.add_all_different(xs)
 if spec.get('sigma'):
  inv={g:x for x,g in enumerate(spec['sigma'])}
  for g,x in inv.items():m.add(xs[g]==x)
 letters=[];channels={};tr=[advance(i,s,a) for s in range(d['states']) for a in range(27)];contexts=[context(i,s) for s in range(d['states'])]
 crib=spec.get('crib',[]);allowed=spec.get('alphabet')
 for b,row in enumerate(ct):
  ss=m.new_int_var(0,d['states']-1,f's{b}_0');m.add(ss==0);out=[]
  for t,g in enumerate(row):
   if t and t in reset_points(d,b):ss=m.new_int_var(0,d['states']-1,f'sreset{b}_{t}');m.add(ss==0)
   ck=(g,b,t);pair=channels.get(ck)
   if pair is None:
    inv=[0]*83
    for z,x in enumerate(atlas_for(d,key,b,t)):inv[x]=z
    al=[z//3 if i%2==0 else z%27 for z in inv];ql=[z%3 if i%2==0 else z//27 for z in inv]
    a=m.new_int_var(0,26,f'a{b}_{t}');q=m.new_int_var(0,2,f'q{b}_{t}')
    m.add_element(xs[g],al,a);m.add_element(xs[g],ql,q);channels[ck]=(a,q)
   else:a,q=pair
   m.add_element(ss,contexts,q)
   if b<len(crib) and t<len(crib[b]) and crib[b][t]>=0:m.add(a==crib[b][t])
   elif allowed:m.add_allowed_assignments([a],[[v] for v in allowed])
   ix=m.new_int_var(0,27*d['states']-1,f'trix{b}_{t}');m.add(ix==27*ss+a)
   sn=m.new_int_var(0,d['states']-1,f's{b}_{t+1}');m.add_element(ix,tr,sn);ss=sn;out.append(a)
  letters.append(out)
 for cl in read(G/'pins/SKELETON1221.json')['levels']['S2c']:
  kept=[c for c in cl if c!=[7,58]]
  for c in kept[1:]:m.add(letters[kept[0][0]][kept[0][1]]==letters[c[0]][c[1]])
 for old in spec.get('block_plaintexts',[]):
  flat=sum(letters,[]);m.add_forbidden_assignments(flat,[sum(old,[])])
 return (m,xs,letters),rr
def solve(spec,cap):
 tick=time.monotonic();d=spec['host'];keys=spec.get('keys',d['orientation_keys']);attempts=[];unknown=False
 for j,key in enumerate(keys):
  remaining=cap-(time.monotonic()-tick)
  if remaining<=.05:unknown=True;break
  clock('solver_key:'+d['name']+':'+str(key),True);built,root_receipt=construct(spec,key)
  if built is None:attempts.append(dict(key=key,status='ROOT_UNSAT',root=root_receipt));continue
  m,xs,aa=built;s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1223
  # Fair orientation scheduling is frozen. A capped orientation is retained
  # UNKNOWN; exhausting later orientations cannot turn it into UNSAT.
  slice_=min(remaining,max(.1,cap/len(keys)));s.parameters.max_time_in_seconds=slice_
  t=time.monotonic();st=s.solve(m);name=s.status_name(st);attempts.append(dict(key=key,status=name,seconds=time.monotonic()-t,cap=slice_,branches=s.num_branches,conflicts=s.num_conflicts))
  if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
   inv=[s.value(x) for x in xs];sigma=[0]*83
   for g,x in enumerate(inv):sigma[x]=g
   pt=[[s.value(a) for a in row] for row in aa]
   assert encode(d,key,sigma,pt)==spec['ct'];assert replay(d,key,sigma,pt)==spec['ct']
   return dict(status='SAT',key=key,sigma=sigma,plaintext=pt,seconds=time.monotonic()-tick,attempts=attempts,exact_reencryption=True,legal_complete_key=True)
  if st!=cp_model.INFEASIBLE:unknown=True
 return dict(status='CAPPED' if unknown or len(attempts)!=len(keys) else 'UNSAT',seconds=time.monotonic()-tick,attempts=attempts,all_orientations_complete=not unknown and len(attempts)==len(keys))
if __name__=='__main__':
 spec=read(sys.argv[1]);out=solve(spec,float(sys.argv[3]));write(sys.argv[2],out)
