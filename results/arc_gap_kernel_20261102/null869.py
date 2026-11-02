"""Residual-position shuffle preserving every detected isomorph verbatim.

No label or copy renaming is used as a null. Histograms, exact opening/fork,
lengths, protected blocks and no-doubles are verified on every call.
"""
from common869 import *
def draw(S,H,trial,arm):
 rng=random.Random(seed('null',trial,arm));fixed=[[False]*len(s)for s in S]
 for b in range(9):
  end=max(next((t for t,(x,y)in enumerate(zip(S[b],S[j]))if x!=y),min(len(S[b]),len(S[j])))for j in range(9)if j!=b)
  for t in range(min(len(S[b]),end+1)):fixed[b][t]=True
 for h in H:
  for t in range(h['n']):fixed[h['i']][h['s']+t]=True;fixed[h['j']][h['u']+t]=True
 out=[];attempts=[]
 for b,row in enumerate(S):
  free=[t for t in range(len(row))if not fixed[b][t]];pool=[row[t]for t in free]
  for attempt in range(100000):
   rng.shuffle(pool);v=row[:]
   for t,c in zip(free,pool):v[t]=c
   if all(x!=y for x,y in zip(v,v[1:])):break
  else:raise RuntimeError('null rejection cap')
  assert collections.Counter(v)==collections.Counter(row)
  assert all(v[t]==row[t]for t in range(len(row))if fixed[b][t]);out.append(v);attempts.append(attempt+1)
 changed=sum(a!=b for x,y in zip(S,out)for a,b in zip(x,y))
 return out,dict(changed=changed,free=sum(not x for s in fixed for x in s),attempts=attempts,blocks=len(H))
