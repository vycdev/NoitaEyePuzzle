#!/usr/bin/env python3
"""Independent fixed-window isomorph counter, including literal brute-force oracle."""
from collections import defaultdict
from itertools import combinations

def pattern(w):
 d={}; out=[]
 for x in w:
  if x not in d:d[x]=len(d)
  out.append(d[x])
 return tuple(out)

def bijection(x,y):
 forward={}; reverse={}
 for a,b in zip(x,y):
  if a in forward and forward[a]!=b or b in reverse and reverse[b]!=a:return False
  forward[a]=b;reverse[b]=a
 return True

def count(b,L,cuts=None,protected=None,slow=False):
 n=len(b); cuts=cuts or {}; protected=protected if protected is not None else [0]*n
 marks=[set() for _ in b]; raw=[set() for _ in b]; match=elig=0; strata={k:[0,0] for k in ('3-4','5-7','8+')}
 def group(r):return '3-4' if r<5 else '5-7' if r<8 else '8+'
 def accept(i,j,x,y):
  nonlocal match,elig
  rx=L-len(set(x)); ry=L-len(set(y))
  if rx>=3 and ry>=3:
   elig+=1
   # Stratum is defined by the first endpoint; exact matches have equal repeat count.
   k=group(rx);strata[k][1]+=1
  iso=bijection(x,y)
  if iso:
   raw[i[0]].update(range(i[1],i[1]+L)); raw[j[0]].update(range(j[1],j[1]+L))
   if rx>=3:
    match+=1;strata[group(rx)][0]+=1
    marks[i[0]].update(range(i[1],i[1]+L));marks[j[0]].update(range(j[1],j[1]+L))
 for a,c in combinations(range(n),2):
  cut=cuts.get((a,c),0)
  aa=[(p,b[a][p:p+L]) for p in range(cut,len(b[a])-L+1)]
  bb=[(p,b[c][p:p+L]) for p in range(cut,len(b[c])-L+1)]
  if slow:
   for p,x in aa:
    for q,y in bb:accept((a,p),(c,q),x,y)
  else:
   eligible_a=[(p,x) for p,x in aa if L-len(set(x))>=3];eligible_b=[(q,y) for q,y in bb if L-len(set(y))>=3]
   elig+=len(eligible_a)*len(eligible_b)
   for p,x in eligible_a:strata[group(L-len(set(x)))][1]+=len(eligible_b)
   index=defaultdict(list)
   for q,y in bb:index[pattern(y)].append(q)
   for p,x in aa:
    for q in index.get(pattern(x),[]):
     raw[a].update(range(p,p+L));raw[c].update(range(q,q+L))
     r=L-len(set(x))
     if r>=3:
      match+=1;strata[group(r)][0]+=1
      marks[a].update(range(p,p+L));marks[c].update(range(q,q+L))
 den=sum(len(x)-protected[i] for i,x in enumerate(b))
 result={'conditioned_positions':sum(sum(p>=protected[i] for p in s) for i,s in enumerate(marks)), 'raw_positions':sum(sum(p>=protected[i] for p in s) for i,s in enumerate(raw)), 'denominator':den,'match_pairs':match,'eligible_pairs':elig,'match_rate':match/elig if elig else None,'strata':strata,'eligible_windows_by_body':[sum(L-len(set(x[p:p+L]))>=3 for p in range(len(x)-L+1)) for x in b], 'unions':[sorted(s) for s in marks], 'raw_unions':[sorted(s) for s in raw]}
 return result
