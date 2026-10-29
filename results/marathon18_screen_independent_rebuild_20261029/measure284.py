#!/usr/bin/env python3
"""Serial standalone packet measurements, with exact Pearson numerators."""
from collections import Counter
from fractions import Fraction
from math import log,sqrt
from lag284 import stats
from structure284 import find,validate,graph
OPEN=(24,24,24,5,9,5,20,20,20)

def pearson(hist,bins):
 n=sum(hist.values())
 return Fraction(bins*sum(x*x for x in hist.values()),n)-n if n else None

def ranks(xs):
 ordered=sorted(range(len(xs)),key=lambda i:xs[i]);out=[0.0]*len(xs);i=0
 while i<len(xs):
  j=i+1
  while j<len(xs) and xs[ordered[j]]==xs[ordered[i]]:j+=1
  for k in ordered[i:j]:out[k]=(i+1+j)/2
  i=j
 return out

def correlation(a,b):
 x=ranks(a);y=ranks(b);mx=sum(x)/len(x);my=sum(y)/len(y)
 xx=sum((v-mx)**2 for v in x);yy=sum((v-my)**2 for v in y)
 return sum((v-mx)*(w-my) for v,w in zip(x,y))/sqrt(xx*yy) if xx and yy else None

def exact(x):return [x.numerator,x.denominator] if x is not None else None

def score(S):
 H=find(S)
 for h in H:validate(S,h)
 structure=graph(S,H); lag=stats(S); bins=lag['bins'];s=lag['S2'];C=[x for x,_ in bins];O=[x for _,x in bins]
 allhist=Counter(v for body in S for v in body); masks=[[t>=OPEN[i] for t in range(len(body))] for i,body in enumerate(S)]
 cm=[m.copy() for m in masks]
 for h in H:
  for t in range(h['n']):cm[h['i']][h['x']+t]=False;cm[h['j']][h['y']+t]=False
 def counts(mask):
  per=[Counter(v for t,v in enumerate(body) if mask[i][t]) for i,body in enumerate(S)]
  singles=sum(per,Counter());adj=Counter((body[t-1],body[t]) for i,body in enumerate(S) for t in range(1,len(body)) if mask[i][t-1] and mask[i][t]);return per,singles,adj
 per,b,adj=counts(masks);_,bc,adjc=counts(cm)
 values={'flatness':exact(pearson(allhist,83)),'b':exact(pearson(b,83)),'bc':exact(pearson(bc,83)),'T_b':exact(pearson(adj,83*82)),'T_bc':exact(pearson(adjc,83*82)),'EW_b':correlation([sum(per[i][x] for i in (0,2,4,6,8)) for x in range(83)],[sum(per[i][x] for i in (1,3,5,7)) for x in range(83)])}
 N=sum(map(sum,(h.values() for h in per)))
 c6=Fraction(sum(2*(83*per[i][a]-sum(per[i].values()))*(83*per[j][a]-sum(per[j].values())) for i in range(9) for j in range(i+1,9) for a in range(83)),83*N) if N else None
 values['C6']=exact(c6)
 if s and all(O[:4]):
  y=[log((C[i]+.5)/O[i]) for i in range(4)];x=[2.5,6.5,12.5,24.5];w=O[:4];xm=sum(v*t for v,t in zip(x,w))/sum(w);ym=sum(v*t for v,t in zip(y,w))/sum(w);den=sum(t*(v-xm)**2 for v,t in zip(x,w));slope=sum(t*(v-xm)*(z-ym) for v,z,t in zip(x,y,w))/den if den else None
  early=(C[0]/O[0])/(sum(C[1:4])/sum(O[1:4])) if sum(C[1:4]) else None
  flat=(C[3]/O[3])/(sum(C[1:3])/sum(O[1:3])) if sum(C[1:3]) else None
  ratio=(early/flat if flat else ('Infinity' if early and flat==0 else None)) if early is not None and flat is not None else None
  marg=[C[0]/s,C[3]/s,slope,ratio]
 else:marg=[None]*4
 doubles=sum(body[t]==body[t-1] for body in S for t in range(1,len(body)))
 onset=(values['b'] is not None and Fraction(*values['b'])>=Fraction('110.904') and s<=66 and c6 is not None and c6>=Fraction('32.5091324') and s>0 and 1000*sum(C[:2])<=227*s)
 return {'passages':H,'structure':structure,'lag':lag,'scalar':values,'marginals155':marg,'doubles':doubles,'onset':onset}
