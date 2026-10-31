print('776_NULL_RESIDUAL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from native776 import *
from functools import lru_cache
clock('stage5_before');assert load(P/'STAGE3_CHECKPOINT.json')['status']=='DONE';start=time.monotonic()
class Hit(C.Structure):_fields_=[(x,C.c_int)for x in ['i','j','s','t','u','v','d','n','rich','literal']]+[('f',C.c_int*83)]
lib=C.CDLL(str(G/'detector776.dylib'));lib.discover.argtypes=[C.c_void_p,C.c_void_p,C.c_int]
DLL.null759.argtypes=[C.c_void_p]*5+[C.c_uint64]+[C.c_void_p]*3
OFF=[0,98,200,317,418,554,677,795,914];events=load(ROOT/'results/tie_kernel_source_20261031/NULL_FAILURE_REPLAY.json')['events'];wanted={x['trial']:x for x in events};found={}
for q in rows(ROOT/'results/tie_kernel_source_20261031/generated/main/packets.jsonl'):
 if q['trial']in wanted and q['id']==wanted[q['trial']]['parent_id']:found[q['trial']]=q
assert len(found)==2;out=[]
for trial,event in sorted(wanted.items()):
 clock('null_residual_trial_before',trial=trial);q=found[trial];assert q['packet_hash']==event['parent_hash'];flat=I(sum(q['S'],[]));hs=(Hit*4096)();n=lib.discover(flat.ctypes.data,C.addressof(hs),4096);assert n>=0;mask=I([0]*1027);fixed=I([0]*1027)
 for i,o in enumerate(OFF):fixed[o:o+OPEN[i]+1]=1
 for h in hs[:n]:
  for t in range(h.n):mask[OFF[h.i]+h.s+t]=1;mask[OFF[h.j]+h.u+t]=1
 output=I([0]*1027);perm=I([0]*83);info=I([0]*11);seed=int(digest([759000000,'null',trial,q['id']])[:16],16);oo=I(OFF);ll=I(L);code=DLL.null759(flat.ctypes.data,mask.ctypes.data,fixed.ctypes.data,oo.ctypes.data,ll.ctypes.data,seed,output.ctypes.data,perm.ctypes.data,info.ctypes.data);assert code==-2;body=next(i for i in range(9)if info[i+2]==0);old=q['S'][body];offset=OFF[body];ff=[int(old[t])if fixed[offset+t]else int(perm[old[t]])if mask[offset+t]else-1 for t in range(len(old))];remaining=collections.Counter(old)
 for v in ff:
  if v>=0:remaining[v]-=1
 assert min(remaining.values())>=0;labels=sorted(v for v,c in remaining.items()if c);counts=tuple(remaining[v]for v in labels);free=sum(counts);upper=math.factorial(free)//math.prod(math.factorial(c)for c in counts);states=0;exact=None;dp_limit=500000;deadline=min(start+540,time.monotonic()+150)
 @lru_cache(None)
 def count(t,last,cc):
  global states
  states+=1
  if states>dp_limit or time.monotonic()>deadline:raise TimeoutError('exact DP state/time bound')
  if t==len(ff):return int(not any(cc))
  if ff[t]>=0:return 0 if ff[t]==last else count(t+1,ff[t],cc)
  total=0
  for j,v in enumerate(labels):
   if cc[j]and v!=last:
    z=list(cc);z[j]-=1;total+=count(t+1,v,tuple(z))
  return total
 method='exact multiset no-adjacent DP'
 try:exact=count(0,-1,counts)
 except TimeoutError:method='exact-DP capped; CP-SAT feasibility plus multinomial upper bound'
 witness=None;status=None
 if exact is None:
  from ortools.sat.python import cp_model
  model=cp_model.CpModel();xs=[model.new_int_var(0,82,'x'+str(t))for t in range(len(ff))]
  for t,v in enumerate(ff):
   if v>=0:model.add(xs[t]==v)
  for t in range(1,len(xs)):model.add(xs[t]!=xs[t-1])
  for v,c in collections.Counter(old).items():
   bs=[]
   for t,x in enumerate(xs):
    z=model.new_bool_var('b'+str(v)+'_'+str(t));model.add(x==v).only_enforce_if(z);model.add(x!=v).only_enforce_if(z.Not());bs.append(z)
   model.add(sum(bs)==c)
  solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=max(1,min(60,start+560-time.monotonic()));z=solver.solve(model);status=solver.status_name(z)
  if z==cp_model.INFEASIBLE:exact=0
  elif z in [cp_model.OPTIMAL,cp_model.FEASIBLE]:
   witness=[solver.value(x)for x in xs];assert collections.Counter(witness)==collections.Counter(old)and all(a!=b for a,b in zip(witness,witness[1:]))and all(v<0 or witness[t]==v for t,v in enumerate(ff))
 lower=exact if exact is not None else int(witness is not None);up=exact if exact is not None else upper;classification='IMPOSSIBLE_RESIDUAL'if exact==0 else'REJECTION_EXHAUSTION'if lower>0 else'UNRESOLVED_FEASIBILITY'
 rec=dict(trial=trial,body=NAMES[body],body_index=body,parent_hash=event['parent_hash'],native_code=code,seed=seed,replay_matches=True,attempt_cap=100000,info=info.tolist(),free_positions=free,residual_counts=dict(remaining),fixed_slots=ff,permutation=perm.tolist(),legal_completion_count=exact,legal_completion_bounds=[str(lower),str(up)],unconstrained_multinomial_completions=str(upper),classification=classification,method=method,dp_states=states,cp_status=status,witness_hash=digest(witness)if witness else None)
 if exact is not None and upper:
  p=exact/upper;rec['per_draw_accept_probability']=p;rec['probability_exhaust_100000']=(1-p)**100000
 if witness:save(str(trial)+'_witness.json',witness,G)
 out.append(rec)
save('NULL_RESIDUALS.json',dict(status='DONE',role='DESCRIPTIVE',same_channel=True,rows=out));save('STAGE5_CHECKPOINT.json',dict(status='DONE',clock=clock('stage5_checkpoint')))
