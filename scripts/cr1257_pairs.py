"""Cheap, exact necessary whole-window pair cuts for edit-price bounds."""
from cr1257_solver import *

def pair_prepass(inst,seed,cap=3):
 beg=time.monotonic();background=inst.oracle(only=set(),mode=2)
 if background['cores']:return dict(window_conflicts=[],forced_windows=[],matching=[],lower=len(inst.ws)+1,background_infeasible=True,examined_pairs=0,total_pairs=len(inst.ws)*(len(inst.ws)-1)//2,complete=False,seconds=time.monotonic()-beg,cap_seconds=cap,law='Fixed background alone has a closed-map or square obstruction; no finite window-only repair exists.')
 windows=[w['id']for w in inst.ws];aa={w:{a for a,v in enumerate(inst.atoms)if v['window']==w}for w in windows};forced=[];edges=[];tested=0
 for w in windows:
  if inst.oracle(only=aa[w],mode=2)['cores']:forced.append(w)
 pairs=list(itertools.combinations(windows,2));random.Random(seed+7100000).shuffle(pairs)
 for a,b in pairs:
  if time.monotonic()-beg>=cap:break
  tested+=1
  if a in forced or b in forced:continue
  if inst.oracle(only=aa[a]|aa[b],mode=2)['cores']:edges.append([a,b])
 # Any vertex-disjoint negative pairs need distinct touched windows. This is
 # a lower-bound certificate, not a claim to a maximum matching or optimum.
 available=[e for e in edges if not set(e)&set(forced)];best=[];rng=random.Random(seed+7200000)
 for _ in range(32):
  rng.shuffle(available);used=set(forced);matching=[]
  for a,b in available:
   if a not in used and b not in used:matching.append([a,b]);used.update((a,b))
  if len(matching)>len(best):best=matching[:]
 assert len(set(sum(best,[])))==2*len(best)
 return dict(window_conflicts=[[w]for w in forced]+edges,forced_windows=forced,matching=best,lower=len(forced)+len(best),examined_pairs=tested,total_pairs=len(pairs),complete=tested==len(pairs),seconds=time.monotonic()-beg,cap_seconds=cap,law='If two whole retained windows already have inconsistent closed maps or a failed square, any commuting repair must touch at least one. Vertex-disjoint pairs plus individually impossible windows require distinct unit-cost touches. These are necessary bounds, not full puzzle keys.')
