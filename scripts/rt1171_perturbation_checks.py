"""Finite endpoint census and additional exact A controls (synthetic only)."""
from rt1171_model import *
from rt1171_run import call

def finite_census():
 out=[]
 for n in range(3,8):
  # Canonical insertion words are a bijection onto even distance <= 2 endpoints.
  words=[[]]+[[[u,v],[w,z]]for v in range(1,n)for z in range(v+1,n)for u in range(v)for w in range(z)]
  ps=[tuple(permutation(s,n))for s in words];assert len(set(ps))==len(ps)
  expected=[]
  for p in itertools.permutations(range(n)):
   q=list(p);d=0
   for v in range(n):
    if q[v]!=v:
     j=q.index(v);q[j],q[v]=q[v],q[j];d+=1
   if d<=2 and d%2==0:expected.append(p)
  assert set(expected)==set(ps);out.append(dict(n=n,endpoints=len(ps),permutations=math.factorial(n)))
 write(R/'ENDPOINT_CENSUS1171.json',dict(status='PASS',rows=out))
if __name__=='__main__':finite_census()
