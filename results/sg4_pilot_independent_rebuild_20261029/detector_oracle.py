"""Detector oracle: independently scan each candidate span, extending bijections."""
from itertools import combinations

def detect(S):
 cuts=[]
 for i,s in enumerate(S):
  common=[]
  for t in S[:i]:
   k=0
   while k<min(len(s),len(t)) and s[k]==t[k]:k+=1
   common.append(k)
  cuts.append(max(common,default=0))
 out=[]
 for i,j in combinations(range(len(S)),2):
  x,y=S[i],S[j]
  for delta in range(-len(x)+1,len(y)):
   lo=max(cuts[i],cuts[j]-delta,0,-delta);hi=min(len(x),len(y)-delta);last=-1
   for st in range(lo,hi):
    f={};b={};literal=0;end=st
    while end<hi:
     u=x[end];v=y[end+delta]
     if f.get(u,v)!=v or b.get(v,u)!=u:break
     f[u]=v;b[v]=u;literal+=u==v;end+=1
    length=end-st
    if end>last and length>=24 and literal*4<=length and length-len(f)>=3:
     out.append({'i':i,'j':j,'start':st,'end':end,'other_start':st+delta,'other_end':end+delta,'offset':delta,'length':length,'strength':length-len(f),'distinct':len(f),'literal_equalities':literal,'arrows':sorted([list(t) for t in f.items()])})
    last=end
 return out
