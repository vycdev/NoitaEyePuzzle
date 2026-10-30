#!/usr/bin/env python3
"""Independent diagonal run recount and slow maximal passage discovery."""
import itertools
from census import prefix

def recount(S,pt):
 h=[0]*64;o=[0]*64
 for a,b in itertools.combinations(S,2):
  p=prefix(a,b)
  if not p or p==min(len(a),len(b)):continue
  for i in range(p+1,min(p+65,len(a),len(b))):o[i-p-1]+=1;h[i-p-1]+=a[i]==b[i]
 cov={k:0 for k in (16,24,32)};den=0
 for a,b in itertools.permutations(pt,2):
  p=prefix(a,b);a=a[p:];b=b[p:];den+=len(a);marks={k:set() for k in cov}
  for shift in range(-len(a)+1,len(b)):
   lo=max(0,-shift);hi=min(len(a),len(b)-shift);start=lo
   for i in range(lo,hi+1):
    if i==hi or a[i]!=b[i+shift]:
     for k in cov:
      if i-start>=k:marks[k].update(range(start,i))
     start=i+1
  for k in cov:cov[k]+=len(marks[k])
 return h,o,{str(k):dict(covered=v,denominator=den,rate=v/den if den else None) for k,v in cov.items()}
def discover(S):
 cut=[max([0]+[prefix(S[i],S[j]) for j in range(i)]) for i in range(len(S))];found=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]
   for shift in range(1-len(a),len(b)):
    lo=max(cut[i],cut[j]-shift,0,-shift);hi=min(len(a),len(b)-shift)
    if hi-lo<24:continue
    furthest=-1
    for start in range(lo,hi):
     forward={};back={};end=start;equal=0
     while end<hi:
      x,y=a[end],b[end+shift]
      if (x in forward and forward[x]!=y) or (y in back and back[y]!=x):break
      forward[x]=y;back[y]=x;equal+=x==y;end+=1
     size=end-start
     if end>furthest and size>=24 and 4*equal<=size and size-len(forward)>=3:found.append((i,j,start,end,start+shift,end+shift,shift,size,size-len(forward),len(forward),equal,tuple(sorted(forward.items()))))
     furthest=max(furthest,end)
 return sorted(found)
def canonical(h):return tuple(h[k] for k in ('i','j','start','end','other_start','other_end','offset','length','strength','distinct','literal_equalities'))+(tuple(sorted(map(tuple,h['arrows']))),)
