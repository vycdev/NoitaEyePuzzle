"""Sliding-window bijection selector; O(total aligned positions), not producer extension search."""
from collections import Counter
from itertools import combinations
from detector import OPEN

def scan(a,b,oa,ob):
 result=[]
 for d in range(1-len(a),len(b)):
  low=max(oa,ob-d,0,-d);high=min(len(a),len(b)-d)
  if high-low<24:continue
  n=Counter(); f={}; inv={}; start=low
  def emit(end):
   length=end-start
   if length<24 or length-len(n)<3:return
   same=sum(a[t]==b[t+d] for t in range(start,end))
   if 4*same>length:return
   result.append((start,end,start+d,end+d,d,length,length-len(n),len(n),same,tuple(sorted(n))))
  for end in range(low,high):
   x,y=a[end],b[end+d]
   if (x in f and f[x]!=y) or (y in inv and inv[y]!=x):
    emit(end)
    while (x in f and f[x]!=y) or (y in inv and inv[y]!=x):
     u,v=a[start],b[start+d];n[u,v]-=1
     if not n[u,v]:del n[u,v];del f[u];del inv[v]
     start+=1
   n[x,y]+=1;f[x]=y;inv[y]=x
  emit(high)
 return result

def all_records(S):
 return sorted((i,j,*h) for i,j in combinations(range(9),2) for h in scan(S[i],S[j],OPEN[i],OPEN[j]))
