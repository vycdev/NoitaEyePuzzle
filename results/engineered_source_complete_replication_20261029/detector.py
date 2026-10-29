"""Candidate maximal partial-bijection detector, independently written.
A candidate is an inclusion-maximal bijection on a diagonal after body prefix cuts.
"""
from core import *
import itertools
OPEN=(24,24,24,5,9,5,20,20,20)
def detect(S):
 out=[]
 for i,j in itertools.combinations(range(9),2):
  a,b=S[i],S[j]
  for offset in range(-len(a)+1,len(b)):
   lo=max(OPEN[i],OPEN[j]-offset,0,-offset);hi=min(len(a),len(b)-offset)
   for s in range(lo,hi-23):
    f={};g={};end=s
    while end<hi:
     x,y=a[end],b[end+offset]
     if (x in f and f[x]!=y) or (y in g and g[y]!=x):break
     f[x]=y;g[y]=x;end+=1
    if end-s<24:continue
    if s>lo:
     x,y=a[s-1],b[s-1+offset]
     if (x not in f or f[x]==y) and (y not in g or g[y]==x):continue
    distinct=len(f);strength=end-s-distinct
    if strength<3:continue
    literal=sum(a[t]==b[t+offset] for t in range(s,end))
    if 4*literal > end-s:continue
    out.append(dict(i=i,j=j,start=s,end=end,other_start=s+offset,other_end=end+offset,offset=offset,length=end-s,strength=strength,distinct=distinct,literal_equalities=literal,arrows=sorted([x,y] for x,y in f.items())))
 return out
