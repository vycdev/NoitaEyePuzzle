"""Tiny exhaustive checks of the detent and one-extra-site projections."""
from cs1213_common import *
def main():
 clock('projection_finite_checks');worker_policy('projection_checks');rng=random.Random(1213090000);path_checks=0;extra_checks=0
 for z in range(180):
  N=5;V=3;n=rng.randrange(1,5);initial=rng.randrange(V);cap=rng.randrange(0,4);masks=[[rng.randrange(1,1<<N)for v in range(V)]for t in range(n)];dp=[[0]*V for c in range(cap+1)];dp[0][initial]=(1<<N)-1
  for masks_t in masks:
   nd=[[0]*V for c in range(cap+1)]
   for c in range(cap+1):
    from_other=0
    if c:
     for q in dp[c-1]:from_other|=q
    for v in range(V):nd[c][v]=(dp[c][v]|from_other)&masks_t[v]
   dp=nd
  actual=0
  for row in dp:
   for mask in row:actual|=mask
  want=0
  for path in itertools.product(range(V),repeat=n):
   transitions=int(path[0]!=initial)+sum(a!=b for a,b in zip(path,path[1:]))
   if transitions>cap:continue
   allow=(1<<N)-1
   for t,v in enumerate(path):allow&=masks[t][v]
   want|=allow
  assert actual==want;path_checks+=1
 for z in range(240):
  N=7;T=rng.randrange(1,6);site=set(rng.sample(range(N),3));perms=[rng.sample(range(N),N)for t in range(T)];inverse=[{x:a for a,x in enumerate(p)}for p in perms]
  actual={x for x in range(N)if all(inverse[i][x]in site or inverse[j][x]in site or inverse[i][x]==inverse[j][x]for i in range(T)for j in range(i+1,T))}
  want=set()
  for extra in range(N):
   want|=set.intersection(*[{p[a]for a in(site|{extra})}for p in perms])
  assert actual==want;extra_checks+=1
 dump('PROJECTION_CHECKS1213',dict(utc=utc(),status='PASS',detent_exhaustive_paths=path_checks,extra_site_exhaustive_images=extra_checks,proof='For a fixed inverse name, a one-extra-site body projects to outside-image preimages having cardinality<=1. Pairwise equality of every two outside preimages is equivalent. The detent bitset DP enumerates exactly all paths from the prefix detent with atmostcchanges, including a change before the first suffix occurrence. Projection across different glyphs forgets shared paths/extra-sites and is necessary only.'))
if __name__=='__main__':main()
