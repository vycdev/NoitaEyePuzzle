from __future__ import annotations
import itertools
import json
import random
from pathlib import Path
from solver import solve_pair


def brute(n, cipher, pair, domains, initial_pairs=None):
    starts = ([(a,b) for a in range(n) for b in range(n) if a!=b]
              if initial_pairs is None else sorted(set(tuple(p) for p in initial_pairs)))
    supported_starts=set(); rank_supports=[set() for _ in cipher]
    for start in starts:
      for ranks in itertools.product(*domains):
        z=list(start); good=True
        for i,(c,q) in enumerate(zip(cipher,ranks)):
          if c==pair[0]: good &= (q==z[0])
          else: good &= (q!=z[0])
          if c==pair[1]: good &= (q==z[1])
          else: good &= (q!=z[1])
          if not good: break
          z=[((q-v if v<=q else v)+1)%n for v in z]
        if good:
          supported_starts.add(start)
          for i,q in enumerate(ranks): rank_supports[i].add(q)
    return sorted(supported_starts), [sorted(x) for x in rank_supports]


def run():
    rng=random.Random(20261005)
    cases=0
    for _ in range(180):
        n=rng.choice((3,4))
        pair=tuple(rng.sample(range(n),2))
        length=rng.randrange(0,6)
        cipher=[rng.randrange(n) for _ in range(length)]
        domains=[]
        for _i in range(length):
            dom=[q for q in range(n) if rng.random()<0.65]
            domains.append(dom)
        starts=None
        if rng.random()<0.35:
            allpairs=[(a,b) for a in range(n) for b in range(n) if a!=b]
            starts=rng.sample(allpairs,rng.randrange(len(allpairs)+1))
        expect_starts,expect_ranks=brute(n,cipher,pair,domains,starts)
        got=solve_pair(n,cipher,pair,domains,starts,transition_cap=2_000_000)
        status="FEASIBLE_PAIR" if expect_starts else "INFEASIBLE_PAIR"
        if got['status']!=status or got['initial_pairs_supported']!=[list(p) for p in expect_starts] or got['rank_supports']!=expect_ranks:
            raise RuntimeError({'case':cases,'input':[n,cipher,pair,domains,starts],'expected':[expect_starts,expect_ranks],'got':got})
        cases+=1
    # Explicit all-allowed and all-impossible endpoints.
    a=solve_pair(3,[0],(0,1),[[0,1,2]])
    if a['status']!='FEASIBLE_PAIR' or not a['initial_pairs_supported']:
        raise RuntimeError('positive endpoint failed')
    b=solve_pair(3,[0],(0,1),[[]])
    if b['status']!='INFEASIBLE_PAIR' or b['initial_pairs_supported'] or b['rank_supports']!=[[]]:
        raise RuntimeError('negative endpoint failed')
    cap=solve_pair(4,[2,1,3],(0,1),[[0,1,2,3]]*3,transition_cap=0)
    if cap['status']!='UNKNOWN_CAP' or cap['initial_pairs_supported'] or cap['rank_supports'] or not cap['partial_support_discarded']:
        raise RuntimeError('cap did not discard partial supports')
    return {'status':'PASS','seed':20261005,'random_bruteforce_cases':cases,'positive_endpoint':a['status'],'negative_endpoint':b['status'],'forced_cap':{'status':cap['status'],'transition_count':cap['transition_count'],'partial_support_discarded':cap['partial_support_discarded']},'meaning':'Exact two-label synchronous relaxation agrees with literal enumeration of all initial ordered pairs and event-rank sequences on these tiny cases. This is not whole-deck feasibility.'}

if __name__=='__main__': print(json.dumps(run(),indent=2))
