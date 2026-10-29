"""Exhaustive equality-kernel check of maximal windows, independent of map extension."""
from selector import cuts

def direct(S):
 C=cuts(S);out=set()
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   for a in range(C[i],len(S[i])-23):
    for b in range(C[j],len(S[j])-23):
     lim=min(len(S[i])-a,len(S[j])-b);L=0
     for k in range(lim):
      x=S[i][a+k];y=S[j][b+k]
      if any((S[i][a+t]==x)!=(S[j][b+t]==y) for t in range(k)):break
      L+=1
     if L<24:continue
     if a>C[i] and b>C[j] and all((S[i][a-1]==S[i][a+t])==(S[j][b-1]==S[j][b+t]) for t in range(L)):continue
     if L-len(set(S[i][a:a+L]))<3:continue
     if 4*sum(x==y for x,y in zip(S[i][a:a+L],S[j][b:b+L]))>L:continue
     out.add((i,j,a,b,L))
 return out
