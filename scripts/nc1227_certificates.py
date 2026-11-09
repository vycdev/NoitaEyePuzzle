"""Extract direct disjoint-support certificates from sealed minimum receipts.

This reads only emitted contradiction supports, not raw Eye/parent packets,
and performs no further puzzle fit. Every disjoint support forces a distinct
released target cell under the frozen necessary conflict clauses.
"""
from nc1227_common import *
from nc1227_engine import GROUPS

def main():
 clock('certificate_extraction');rows=[]
 for kind in GROUPS:
  for r in read(R/f'EYE_{kind}_1227.json')['rows']:
   pool=r['pool'];full=read(ROOT/r['full_receipt']['path']);allowed=set(POOLS[pool]);raw=[set(map(tuple,c))&allowed for c in full.get('cores',[])]
   if r['status']=='INFEASIBLE_POOL':
    rows.append(dict(group=kind,pool=pool,minimum='INFINITE',unreleasable_core=r.get('unreleasable_core')));continue
   unique=sorted({tuple(sorted(c))for c in raw if c},key=lambda c:(len(c),c));best=[]
   for attempt in range(16):
    ordered=unique.copy()
    if attempt:
     rng=random.Random(3122901000+attempt);rng.shuffle(ordered);ordered.sort(key=len)
    used=set();chosen=[]
    for core in ordered:
     if not set(core)&used:used.update(core);chosen.append(core)
    if len(chosen)>len(best):best=chosen
   assert r['lower'] is None or len(best)<=r['lower']
   rows.append(dict(group=kind,pool=pool,disjoint_lower_bound=len(best),six_releases_refuted=len(best)>=7,disjoint_supports=[[[b,t]for b,t in core]for core in best],source=r['full_receipt']))
 dump('DISJOINT_CERTIFICATES1227',dict(utc=utc(),code=pin(Path(__file__)),rows=rows,proof='Each already emitted necessary conflict clause requires deleting at least one of its allowed actual target cells. Disjoint supports therefore require distinct deleted cells. No new target input access, score, solver call or power credit.'))
 print([(r['group'],r['pool'],r.get('disjoint_lower_bound',r.get('minimum')))for r in rows])
if __name__=='__main__':main()
