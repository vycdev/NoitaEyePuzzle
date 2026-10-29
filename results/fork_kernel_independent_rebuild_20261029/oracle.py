#!/usr/bin/env python3
"""Independent scalar history and probability sum; never uses production clock."""
import itertools,math

def sums(pt,b):
 total=first=0.;n=0
 for a,c in itertools.combinations(pt,2):
  m=min(len(a),len(c));d=next((k for k in range(m) if a[k]!=c[k]),None)
  if d is None or d==0 or d+1>=m:continue
  for t in range(d+1,min(m,d+33)):
   lag=t-d
   if a[t]!=c[t]:p=1/(1+math.exp(-b[0]))
   else:
    prior=[v for v in range(d,t) if a[v]!=c[v]];gap=t-prior[-1];z=b[2]-math.exp(b[3])*(len(prior)-1)+b[4]*math.log1p(gap)+b[5]*math.log(lag);q=1/(1+math.exp(-b[1]));p=q+(1-q)/(1+math.exp(-z))
   total+=p;first+=p if lag<=8 else 0;n+=1
 return total,first,n
def history(a,c):
 m=min(len(a),len(c));d=next((k for k in range(m) if a[k]!=c[k]),None)
 if d is None or d==0 or d+1>=m:return []
 out=[]
 for t in range(d+1,min(m,d+33)):
  prior=[v for v in range(d,t) if a[v]!=c[v]];same=int(a[t]==c[t]);out.append((t-d,same,len(prior),len(prior)+(1-same),t-prior[-1] if same else 0,t))
 return out
