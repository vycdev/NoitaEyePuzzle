"""Own implementation of 2048-step feasibility-conditioned block null."""
import hashlib,json,random
from collections import Counter

def lcp(a,b):
 for k,(x,y) in enumerate(zip(a,b)):
  if x!=y:return k
 return min(len(a),len(b))

def constraints(S,H):
 protected=[set() for _ in S];blocks=[set() for _ in S]
 for i,a in enumerate(S):
  for j,b in enumerate(S):
   if i!=j:protected[i].update(range(min(len(a),lcp(a,b)+1)))
 for h in H:
  blocks[h['i']].update(range(h['start'],h['end']));blocks[h['j']].update(range(h['other_start'],h['other_end']))
 return protected,blocks

def audit(S,T,H,perm):
 fixed,blocks=constraints(S,H)
 if sorted(perm)!=list(range(83)) or len(S)!=len(T):raise ValueError('permutation or shape')
 for i,(a,b) in enumerate(zip(S,T)):
  if len(a)!=len(b) or Counter(a)!=Counter(b):raise ValueError('histogram')
  if any(a[t]!=b[t] for t in fixed[i]):raise ValueError('fixed prefix or fork')
  if any(b[t]!=perm[a[t]] for t in blocks[i]):raise ValueError('block')
  if any(x==y for x,y in zip(b,b[1:])):raise ValueError('double')
 return True

def generate(S,H,trial,arm):
 fixed,blocks=constraints(S,H);locked=[a|b for a,b in zip(fixed,blocks)];hist=[Counter(s) for s in S]
 seed=hashlib.sha256(json.dumps([350000000,'block-null',trial,arm],separators=(',',':')).encode()).digest();rng=random.Random(int.from_bytes(seed,'big'));perm=list(range(83));accepted=0
 def partial(p):
  out=[]
  for i,s in enumerate(S):
   row=[None]*len(s)
   for t in locked[i]:
    v=p[s[t]] if t in blocks[i] else s[t]
    if t in fixed[i] and v!=s[t]:return None
    row[t]=v
   cnt=Counter(v for v in row if v is not None)
   if any(n>hist[i][x] for x,n in cnt.items()) or any(x is not None and y is not None and x==y for x,y in zip(row,row[1:])):return None
   out.append(row)
  return out
 for _ in range(2048):
  x,y=rng.sample(range(83),2);perm[x],perm[y]=perm[y],perm[x]
  if partial(perm) is None:perm[x],perm[y]=perm[y],perm[x]
  else:accepted+=1
 out=partial(perm)
 for i,row in enumerate(out):
  remaining=hist[i]-Counter(x for x in row if x is not None);free=[t for t,x in enumerate(row) if x is None]
  for _ in range(10000):
   q=row[:];c=remaining.copy();ok=True
   for t in free:
    left=q[t-1] if t else None;right=q[t+1] if t+1<len(q) else None
    choices=[(v,n) for v,n in sorted(c.items()) if n>0 and v!=left and v!=right];total=sum(n for _,n in choices)
    if not total:ok=False;break
    v=rng.randrange(total)
    for sym,n in choices:
     if v<n:break
     v-=n
    q[t]=sym;c[sym]-=1
   if ok:out[i]=q;break
  else:raise RuntimeError('null residual fill exhausted')
 audit(S,out,H,perm)
 return out,{'permutation':perm,'accepted':accepted,'proposals':2048,'changed':sum(x!=y for a,b in zip(S,out) for x,y in zip(a,b))}
