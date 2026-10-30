import json,random,time
from depth673 import H,calibrate,brute
start=time.monotonic();rng=random.Random(673)
for n in range(2,20):
 for _ in range(50):
  refs=[{f:rng.choice([None,'INF',-1,0,0,1,2]) for f in H} for i in range(n)]
  target={f:rng.choice([None,'INF',-1,0,0,1,2]) for f in H};a=calibrate(target,refs);b=brute(target,refs)
  assert (a['count'],a['p'],a['reference_count_distribution'])==(b[0],b[1],dict(sorted(b[2].items())))
assert calibrate({f:0 for f in H},[])['undefined']
a=[{f:0 for f in H} for _ in range(4096)]
z=calibrate(a[0],a);s=calibrate({f:1 for f in H},a)
assert z['p']==.5 and z['count']==0 and s['p']==0 and s['count']==16
print(json.dumps({'small_random_cases':900,'all_tied':z,'shifted':s,'elapsed_seconds':time.monotonic()-start},indent=2))
