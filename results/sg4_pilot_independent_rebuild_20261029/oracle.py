"""Independent histogram and lag oracle, using indexed arrays and pair windows."""
import math,itertools
from rebuild import OPEN

def check(S,H):
 marks=[[0]*len(s) for s in S]
 for h in H:
  for p in range(h['start'],h['end']):marks[h['i']][p]=1
  for p in range(h['other_start'],h['other_end']):marks[h['j']][p]=1
 counts=[[0]*83 for _ in range(3)]; transitions=[[0]*6806 for _ in range(2)];east=[[0]*83 for _ in range(2)]; per=[]
 for i,s in enumerate(S):
  v=[0]*83
  for p,x in enumerate(s):
   counts[0][x]+=1
   if p>=OPEN[i]:
    counts[1][x]+=1;east[i%2][x]+=1;v[x]+=1
    if not marks[i][p]:counts[2][x]+=1
   if p+1<len(s) and p>=OPEN[i]:
    y=s[p+1]
    if x!=y:
     ix=x*82+y-(y>x);transitions[0][ix]+=1
     if not marks[i][p] and not marks[i][p+1]:transitions[1][ix]+=1
  per.append(v)
 def chi(v):
  n=sum(v);return (len(v)*sum(k*k for k in v)-n*n)/n if n else None
 def ranks(v):return [sum(t<x for t in v)+(sum(t==x for t in v)-1)/2 for x in v]
 x,y=map(ranks,east);mx=sum(x)/83;my=sum(y)/83;den=math.sqrt(sum((v-mx)**2 for v in x)*sum((v-my)**2 for v in y));ew=sum((a-mx)*(b-my) for a,b in zip(x,y))/den if den else None
 sizes=[len(s)-OPEN[i] for i,s in enumerate(S)];N=sum(sizes);c6=sum((per[i][v]-sizes[i]/83)*(per[j][v]-sizes[j]/83) for v in range(83) for i in range(9) for j in range(i+1,9))*166/N
 lag=[0]*64;op=[0]*64
 for i,j in itertools.combinations(range(9),2):
  x,y=S[i],S[j];n=min(len(x),len(y));d=next((p for p in range(n) if x[p]!=y[p]),n)
  if d==0 or d==n:continue
  a=x[d+1:d+65];b=y[d+1:d+65]
  for k,(u,v) in enumerate(zip(a,b)):op[k]+=1;lag[k]+=u==v
 return dict(flatness=chi(counts[0]),b=chi(counts[1]),bc=chi(counts[2]),T_b=chi(transitions[0]),T_bc=chi(transitions[1]),EW_b=ew,C6=c6,lag_counts=lag,lag_opportunities=op)
