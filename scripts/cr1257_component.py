"""Sufficient commuting completion on the observed arrow components.
Failure here is UNKNOWN globally; every positive full permutation is checked.
"""
from cr1257_sat import *
import cr1257_exact as ex

def construct(maps,n=83,cap=150):
 beg=time.monotonic();fs=ex.canonical(maps);prop=ex.abelian_propagate(fs,n);assert prop['status']!='INFEASIBLE';forced=prop['maps'];d=DSU(n)
 for f in forced:
  for x,y in f.items():d.union(x,y)
 cc=collections.defaultdict(list)
 for x in range(n):cc[d.find(x)].append(x)
 groups=sorted(cc.values(),key=lambda a:-len(a));ps=[list(range(n))for _ in forced];records=[]
 for group in groups:
  if len(group)==1:continue
  ix={x:k for k,x in enumerate(group)};local=[{ix[x]:ix[y]for x,y in f.items()if x in ix}for f in forced];selected=ex.canonical(local);trial=ex.cheap_completion(selected,len(group))
  if not ex.commuting(trial):
   remaining=cap-(time.monotonic()-beg)
   if remaining<=0:return dict(status='UNKNOWN_COMPONENT_CAP',components=records,component_sizes=list(map(len,groups)))
   r=ex.commute_cp(selected,len(group),min(60,remaining));records.append(dict(size=len(group),maps=len(selected),result={k:v for k,v in r.items()if k!='permutations'}))
   if r['status']!='FEASIBLE':return dict(status='UNKNOWN_COMPONENT_CONSTRUCTION',components=records,component_sizes=list(map(len,groups)))
   trial=r['permutations']
  for k,f in enumerate(local):
   if all(x==y for x,y in f.items()):p=list(range(len(group)))
   else:p=next(p for p,g in zip(trial,selected)if all(g.get(x)==y for x,y in f.items()))
   for x,y in enumerate(p):ps[k][group[x]]=group[y]
 assert ex.extends(ps,fs,n)and ex.commuting(ps)
 return dict(status='FEASIBLE',method='verified_existing_arrow_component_completion',permutations=ps,components=records,component_sizes=list(map(len,groups)),seconds=time.monotonic()-beg)

def run():
 clock('component_extension_before');rows=[]
 for tag in ('S3','U'):
  out=read(G/f'eye_final_{tag}_comm_True.json');assert 'maps'in out
  r=construct(out['maps'],cap=150)
  if r['status']=='FEASIBLE':
   gen=ex.cyclic_generator(r['permutations'],83)
   if gen:r['c']=dict(status='FEASIBLE',method='verified_generator_of_constructed_commuting_maps',**gen)
   else:r['c']=ex.cyclic_cp(ex.canonical(out['maps']),83,30)
  write(G/f'component_extension_{tag}_True.json',r);rows.append(dict(tag=tag,result={k:v for k,v in r.items()if k not in ('permutations','c')}));dump('COMPONENT_EXTENSIONS',dict(rows=rows));print(tag,{k:v for k,v in r.items()if k not in ('permutations','c')},flush=True);clock('component_extension_checkpoint',tag=tag,status=r['status'])
 clock('component_extension_complete')
if __name__=='__main__':run()
