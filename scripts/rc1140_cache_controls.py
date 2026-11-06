"""Fresh all-source finite controls for the exact duplicate-state DFScache."""
from rc1140_redteam import *
def main():
 clock('stage4_cache_controls_before');build();rows=[]
 for i in range(12):
  family=['FINITE','DECK'][i%2];n=11;A=3;H=5;mask=1+i%3;rng=random.Random(1140360000+i);key=[rng.randrange(1,n),rng.randrange(n)];pt=[[rng.randrange(A) for _ in range(H)]];ct=literal35(family,mask,key,pt,n,A,99)[0];ct[0]=ct[1]=-1
  actual=partial(family,mask,ct,n,A);uncached=dfs(family,mask,ct,n,A);expected=[]
  for u in range(1,n):
   for v in range(n):
    if any(all(g<0 or out[t]==g for t,g in enumerate(ct)) for word in itertools.product(range(A),repeat=H) for out in literal35(family,mask,[u,v],[word],n,A,99)):expected.append([0,u,v])
  assert actual['status']=='COMPLETE' and actual['keys']==expected and [[0,*k] for k in uncached]==expected
  rows.append(dict(case=i,seed=1140360000+i,family=family,n=n,A=A,mask=mask,all_source_words=3**H,all_namings=110,two_leading_omitted_cells=True,source0and2_share_action=True,complete_cached_uncached_literal_key_sets_equal=True,keys=len(expected)))
 write(R/'INDEPENDENT_DFS_CACHE_CONTROLS1140.json',dict(status='PASS',fresh_reduced=rows,exactness='The DFSstill loops over every source letter. For each fixed naming it caches only a completely exhausted identical physical state at the same clock. FINITEhas no hidden history beyondq; DECKhas none beyond its current permutation. A cachehit substitutes an already proved identical subproblem, not a language or state relaxation. Source0and2exercise duplicate actions explicitly. The1137DFSdoes not use this cache.',qualification='Additional audit after production, not retrospective admission or recovery credit. Initial12reduced controls and2proved faults passed before the original sample; cached continuation repeated them and passed a separate fresh12case241fact-envelope audit.'))
 clock('stage4_cache_controls_complete',cases=12)
if __name__=='__main__':main()
