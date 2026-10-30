"""Feasibility-conditioned block-label permutation and residual shuffle."""
import random,hashlib,json,collections
from detector_audit import prefix
N=83

def masks(S,H):
 fixed=[set() for _ in S];block=[set() for _ in S]
 for i,a in enumerate(S):
  for j,b in enumerate(S):
   if i!=j:
    d=prefix(a,b)
    fixed[i].update(range(min(len(a),d+1)))
 for h in H:
  block[h['i']].update(range(h['start'],h['end']))
  block[h['j']].update(range(h['other_start'],h['other_end']))
 return fixed,block

def make(S,H,trial,arm):
 fixed,block=masks(S,H); locked=[a|b for a,b in zip(fixed,block)];hist=[collections.Counter(s) for s in S]
 seed=int.from_bytes(hashlib.sha256(json.dumps([305000000,'block-null',trial,arm],separators=(',',':')).encode()).digest(),'big');r=random.Random(seed)
 perm=list(range(N));accepted=0; moves=[]
 def build(p):
  out=[]
  for i,s in enumerate(S):
   row=[None]*len(s)
   for t in locked[i]:
    v=p[s[t]] if t in block[i] else s[t]
    if t in fixed[i] and v!=s[t]:return None
    row[t]=v
   cnt=collections.Counter(v for v in row if v is not None)
   if any(n>hist[i][v] for v,n in cnt.items()):return None
   if any(a is not None and b is not None and a==b for a,b in zip(row,row[1:])):return None
   out.append(row)
  return out
 for _ in range(2048):
  x,y=r.sample(range(N),2);perm[x],perm[y]=perm[y],perm[x]
  if build(perm) is None:perm[x],perm[y]=perm[y],perm[x]
  else:accepted+=1; moves.append([x,y])
 rows=build(perm);assert rows is not None
 for i,row in enumerate(rows):
  remaining=hist[i]-collections.Counter(v for v in row if v is not None)
  free=[t for t,v in enumerate(row) if v is None]
  for attempt in range(10000):
   tmp=row[:];count=remaining.copy();success=True
   for t in free:
    prev=tmp[t-1] if t else None;after=tmp[t+1] if t+1<len(tmp) else None
    choices=[(v,n) for v,n in sorted(count.items()) if n>0 and v!=prev and v!=after];total=sum(n for _,n in choices)
    if not total:success=False;break
    u=r.randrange(total)
    for v,n in choices:
     if u<n:break
     u-=n
    tmp[t]=v;count[v]-=1
   if success:rows[i]=tmp;break
  else:raise RuntimeError('null residual shuffle exhausted 10000 restarts')
 audit(S,rows,H,perm)
 return rows,{'permutation':perm,'accepted':accepted,'proposals':2048,'free_positions':sum(len(s)-len(x) for s,x in zip(S,locked)),'changed_positions':sum(a!=b for x,y in zip(S,rows) for a,b in zip(x,y)), 'changed_sites':[[i,t] for i,(x,y) in enumerate(zip(S,rows)) for t,(a,b) in enumerate(zip(x,y)) if a!=b], 'accepted_moves':moves}

def audit(S,T,H,perm):
 fixed,block=masks(S,H)
 assert len(S)==len(T)
 for i,(a,b) in enumerate(zip(S,T)):
  assert len(a)==len(b) and collections.Counter(a)==collections.Counter(b)
  assert all(a[t]==b[t] for t in fixed[i])
  assert all(b[t]==perm[a[t]] for t in block[i])
  assert all(x!=y for x,y in zip(b,b[1:]))
 for a,b,c,d in zip(S,T,S,T):assert len(a)==len(b)
 return True
