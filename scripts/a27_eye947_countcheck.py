"""Finite brute controls and original-DP equivalence for independent947 counts."""
from a27_eye947_common import *
from a27_eye947_counts import route_number,countwords,ROUTES
from a27_speed946_collect import countwords as original
import random,itertools,collections

def main():
 checkpoint('stage2_countcheck_before');t=time.monotonic();rng=random.Random(947030000);checks=0;catalogue=0
 for A in [2,3,4]:
  cases=[tuple([-1]*6)]+[tuple([rng.randrange(A)if j in inds else-1 for j in range(6)])for inds in [(0,1),(0,5),(2,4),(1,3),(0,2,4),(1,2,3,5)]]
  for fixed in cases:
   counts=collections.Counter()
   for w in itertools.product(range(A),repeat=6):
    if any(x>=0 and w[j]!=x for j,x in enumerate(fixed)):continue
    route=tuple(sorted(range(6),key=lambda j:(w[j],j)));counts[route]+=1;catalogue+=1
   for r,route in enumerate(ROUTES):assert route_number(r,fixed,A)==counts[route],('BRUTE_COUNT',A,r,fixed);checks+=1
 for _ in range(48):
  labels=[[rng.randrange(720),rng.randrange(1,83),rng.randrange(83)]for _ in range(rng.randrange(1,80))];fixed=tuple(rng.randrange(27)if rng.random()<.45 else-1 for _ in range(6));assert countwords(labels,fixed,27)==original(labels,fixed,27);checks+=1
 save(R/'COUNT_CONTROLS.json',dict(label='PASS',brute_route_checks=checks-48,original_dp_checks=48,enumerated_keyword_instances=catalogue,seed=947030000,formula='weakly increasing anchors after subtracting cumulative descents',source_sha256=sha(ROOT/'scripts/a27_eye947_counts.py')));charge('stage2_countcheck',time.monotonic()-t);checkpoint('stage2_countcheck_after')
if __name__=='__main__':main()
