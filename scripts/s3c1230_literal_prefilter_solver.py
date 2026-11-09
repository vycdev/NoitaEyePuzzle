"""Same legal literal-release R_S2c model, exact equality prefilter before CP.

This is a new tail solver, never a modification to ROOT1230 or the running
release pilot. All new pilots/gates pin this code before generating plants.
"""
from s3c1230_literal_solver import construct,cp_model
from s3c1230_root import *
def literal_edges():
 return [(kept[0],c)for cl in read(G/'pins/SKELETON1221.json')['levels']['S2c']for kept in [[c for c in cl if c!=[7,58]]]for c in kept[1:]]
def solve(spec,cap):
 tick=time.monotonic();d=spec['host'];allkeys=spec.get('keys',d['orientation_keys']);attempts=[];eligible=[];refined={};unknown=False
 for key in allkeys:
  if time.monotonic()-tick>=cap:return dict(status='CAPPED',seconds=time.monotonic()-tick,attempts=attempts,phase='S3_ROOT_PREFILTER')
  clock('prefilter:'+d['name']+':'+str(key),True);rr,dom=key_s3(d,key,spec['ct'],es=literal_edges())
  if rr['status']=='REJECTS':attempts.append(dict(key=key,status='S3_ROOT_UNSAT',root=rr))
  else:eligible.append(key);refined[key]=dom
 for j,key in enumerate(eligible):
  if cap-(time.monotonic()-tick)<=.05:unknown=True;break
  built,rr=construct(spec,key)
  if built is None:attempts.append(dict(key=key,status='BASE_ROOT_UNSAT',root=rr));continue
  remaining=cap-(time.monotonic()-tick)
  if remaining<=.05:unknown=True;break
  m,xs,aa=built
  for g,mask in refined[key].items():m.add_allowed_assignments([xs[g]],[[x]for x in range(83)if mask>>x&1])
  s=cp_model.CpSolver();s.parameters.num_search_workers=1;s.parameters.random_seed=1223
  slice_=remaining/(len(eligible)-j);s.parameters.max_time_in_seconds=slice_;t=time.monotonic();st=s.solve(m);attempts.append(dict(key=key,status=s.status_name(st),seconds=time.monotonic()-t,cap=slice_,branches=s.num_branches,conflicts=s.num_conflicts))
  if st in (cp_model.OPTIMAL,cp_model.FEASIBLE):
   inv=[s.value(x)for x in xs];sigma=[inv.index(x)for x in range(83)];pt=[[s.value(a)for a in row]for row in aa];assert encode(d,key,sigma,pt)==spec['ct'];assert replay(d,key,sigma,pt)==spec['ct'];assert all(pt[c[0]][c[1]]==pt[v[0]][v[1]]for c,v in literal_edges())
   return dict(status='SAT',key=key,sigma=sigma,plaintext=pt,seconds=time.monotonic()-tick,attempts=attempts,exact_reencryption=True,legal_complete_key=True,prefilter_survivors=len(eligible))
  if st!=cp_model.INFEASIBLE:unknown=True
 complete=len(attempts)==len(allkeys)and not unknown
 return dict(status='UNSAT'if complete else'CAPPED',seconds=time.monotonic()-tick,attempts=attempts,all_orientations_complete=complete,prefilter_survivors=len(eligible))
if __name__=='__main__':write(sys.argv[2],solve(read(sys.argv[1]),float(sys.argv[3])))
