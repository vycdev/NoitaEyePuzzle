"""Maximal partial-bijection windows and independent run segmentation."""
from collections import defaultdict,Counter
from itertools import combinations,groupby

def scan(S):
 cuts=[max([0]+[next((k for k,(x,y) in enumerate(zip(s,t)) if x!=y),min(len(s),len(t))) for t in S[:i]]) for i,s in enumerate(S)]
 out=[]
 for i,j in combinations(range(len(S)),2):
  x,y=S[i],S[j]
  for delta in range(1-len(x),len(y)):
   lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(x),len(y)-delta);prev=-1
   for start in range(lo,hi-23):
    a={};b={};end=start;ident=0
    while end<hi:
     u,v=x[end],y[end+delta]
     if (u in a and a[u]!=v) or (v in b and b[v]!=u):break
     a[u]=v;b[v]=u;ident+=u==v;end+=1
    if end>prev and end-start>=24 and 4*ident<=end-start and end-start-len(a)>=3:
     out.append(dict(i=i,j=j,start=start,end=end,other_start=start+delta,other_end=end+delta,offset=delta,length=end-start,strength=end-start-len(a),distinct=len(a),literal_equalities=ident,arrows=sorted([list(p) for p in a.items()])))
    prev=end
 return out

def offsets(H):
 d=defaultdict(set)
 for h in H:d[h['i'],h['j']].add(h['offset'])
 return {f'{i},{j}':sorted(d[i,j]) for i,j in combinations(range(9),2)}

def runs(S):
 hist=Counter();spans=[]
 for i,j in combinations(range(len(S)),2):
  x,y=S[i],S[j];n=min(len(x),len(y));d=next((t for t in range(n) if x[t]!=y[t]),n)
  t=d+1
  while t<n:
   if x[t]!=y[t]:t+=1;continue
   start=t
   while t<n and x[t]==y[t]:t+=1
   hist[t-start]+=1
   if t-start>=13:spans.append(dict(i=i,j=j,divergence=d,start=start,end=t,length=t-start))
 return dict(sorted(hist.items())),spans
