"""Verified sufficient abelian completion using padded cyclic action orbits.
Each known arrow component gets its own cyclic orbit and independent shifts.
No failure of this construction is a global infeasibility result.
"""
from cr1257_sat import *
import cr1257_exact as ex
from ortools.sat.python import cp_model

def construct(maps,n=83,cap=120):
 beg=time.monotonic();fs=ex.canonical(maps);p=ex.abelian_propagate(fs,n);assert p['status']!='INFEASIBLE';fs=p['maps'];d=DSU(n);used=set()
 for f in fs:
  for x,y in f.items():d.union(x,y);used.update((x,y))
 cc=collections.defaultdict(list)
 for x in range(n):cc[d.find(x)].append(x)
 groups=sorted([g for g in cc.values()if len(g)>1],key=lambda g:-len(g));free=[x for x in range(n)if x not in used];ps=[list(range(n))for _ in fs];h=list(range(n));records=[]
 for group in groups:
  found=None
  for length in range(len(group),len(group)+len(free)+1):
   if time.monotonic()-beg>=cap:break
   model=cp_model.CpModel();pos={x:model.new_int_var(0,length-1,f'p{x}')for x in group};model.add(pos[group[0]]==0);model.add_all_different(list(pos.values()));ee=[];gauge=False
   for k,f in enumerate(fs):
    local={x:y for x,y in f.items()if x in pos};e=model.new_int_var(0,length-1,f'e{k}');ee.append(e)
    if not local:model.add(e==0)
    for x,y in local.items():
     v=model.new_int_var(-length,2*length,f'v{k}_{x}');model.add(v==e+pos[x]-pos[y]);model.add_modulo_equality(0,v,length)
     if not gauge and x!=y:model.add_allowed_assignments([e],[[z]for z in range(1,length)if length%z==0]);gauge=True
   solver=cp_model.CpSolver();solver.parameters.num_search_workers=1;solver.parameters.max_time_in_seconds=min(.5,max(.001,cap-(time.monotonic()-beg)));solver.parameters.random_seed=1257;code=solver.solve(model)
   if code in (cp_model.FEASIBLE,cp_model.OPTIMAL):found=(length,{x:solver.value(pos[x])for x in group},[solver.value(e)for e in ee]);break
  if found is None:return dict(status='UNKNOWN_NO_CONSTRUCTED_ORBIT',components=records,failed_component_size=len(group),free_cards=len(free),seconds=time.monotonic()-beg)
  length,coords,shifts=found;orbit=[None]*length
  for x,k in coords.items():orbit[k]=x
  for k in range(length):
   if orbit[k]is None:orbit[k]=free.pop(0)
  for k,x in enumerate(orbit):
   h[x]=orbit[(k+1)%length]
   for j,e in enumerate(shifts):ps[j][x]=orbit[(k+e)%length]
  records.append(dict(known=len(group),orbit_length=length,extra=length-len(group)))
 assert ex.extends(ps,ex.canonical(maps),n)and ex.commuting(ps)
 return dict(status='FEASIBLE',method='verified_padded_cyclic_orbits_independent_shifts',permutations=ps,H_orbit_union=h,components=records,seconds=time.monotonic()-beg)

def run():
 clock('padded_orbit_before');rows=[]
 for tag in ('S3','U'):
  out=read(G/f'eye_final_{tag}_comm_True.json');r=construct(out['maps'],cap=120)
  if r['status']=='FEASIBLE':
   gen=ex.cyclic_generator(r['permutations'],83)
   r['c']=dict(status='FEASIBLE',method='verified_generator',**gen)if gen else ex.cyclic_cp(ex.canonical(out['maps']),83,30)
  write(G/f'padded_extension_{tag}_True.json',r);rows.append(dict(tag=tag,result={k:v for k,v in r.items()if k not in ('permutations','H_orbit_union','c')}));dump('PADDED_EXTENSIONS',dict(rows=rows));print(tag,rows[-1]['result'],flush=True);clock('padded_orbit_checkpoint',tag=tag,status=r['status'])
 clock('padded_orbit_complete')
if __name__=='__main__':run()
