"""Production-framing replay diagnostic: hidden names, complete source supplied.

This supplements the pre-census reduced hidden-name power checks; it does not
retroactively change their scope or the census settings or grade.
"""
from fs1182_common import *
from fs1182_census import query
from concurrent.futures import ThreadPoolExecutor

def one(i):
 name=['BELL24','RUNOMETER4','KNIGHT83','XORSHIFT127'][i];death=[100,103,400,403][i];seed=1182100300+i;rng=random.Random(seed);pt=[[25]*n for n in L];key=dict(sigma=rng.sample(range(83),83));ct=physical(name,key,pt);before=prefix(ct,death-1);used=set(sum(before,[]));new=next(g for g in range(83) if g not in used);left=death-1
 for b,row in enumerate(ct):
  if left<len(row):t=left;break
  left-=len(row)
 old=ct[b][t];assert old in used;ct[b][t]=new;lo=0;hi=1027;trace=[]
 while hi-lo>1:
  h=(hi+lo)//2;rr,m=query(dict(name=name,ct=prefix(ct,h),crib=pt),f'physical_power_{i}_{h}',10);assert rr['status'] in ('SAT','UNSAT');trace.append(m|dict(horizon=h))
  if rr['status']=='SAT':lo=h
  else:hi=h
 assert hi==death
 return dict(name=name,seed=seed,known_death=death,returned_death=hi,naming_hidden=True,full_source_supplied=True,trace=trace,proof='Every earlier cell has the explicit legal key. Repeated z resets state0 after each cell. At the fault a fresh glyph is forced by the supplied source to a charted coordinate already occupied by an earlier glyph; injectivity forbids this exactly at that cell.',scope='Post-census independent production-framing diagnostic; no recovery credit and no change to the pre-census reduced power check.')

if __name__=='__main__':
 clock('stage5_physical_power_start')
 with ThreadPoolExecutor(max_workers=2) as pool:rows=list(pool.map(one,range(4)))
 write(R/'POWER_PHYSICAL1182.json',dict(status='PASS',cases=rows));clock('stage5_physical_power_complete')
