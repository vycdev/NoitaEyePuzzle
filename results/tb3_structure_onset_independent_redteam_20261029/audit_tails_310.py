"""Second element-by-element allocation recurrence for post-seal p-value audit."""
from collections import Counter
from fractions import Fraction
from math import comb
from bisect import bisect_left,bisect_right
from inference_310 import FIELDS,ranks

def tail(rows,f):
 groups=[];observed=0;mean=Fraction(0);den=1
 for language in ('en','fi'):
  group=[r for r in rows if r['language']==language];k=sum(r['onset'] for r in group); vals=[r['hits'][f] if f in FIELDS[:6] else (Fraction(r[f]) if f in ('b','C6') else r[f]) for r in group]
  vals=[int(x) for x in vals] if f in FIELDS[:6] else ranks(vals)
  dp=[Counter() for _ in range(k+1)];dp[0][0]=1
  for v in vals:
   for i in range(k,0,-1):
    for total,count in list(dp[i-1].items()):dp[i][total+v]+=count
  assert sum(dp[k].values())==comb(len(vals),k)
  groups.append(dp[k]);observed+=sum(x for x,r in zip(vals,group) if r['onset']);mean+=Fraction(k*sum(vals),len(vals));den*=comb(len(vals),k)
 extreme=abs(observed-mean);lo=mean-extreme;hi=mean+extreme
 if lo==hi:return Fraction(1)
 keys=sorted(groups[1]);prefix=[0]
 for x in keys:prefix.append(prefix[-1]+groups[1][x])
 lf=lo.numerator//lo.denominator;hc=-(-hi.numerator//hi.denominator)
 num=sum(c*(prefix[bisect_right(keys,lf-x)]+prefix[-1]-prefix[bisect_left(keys,hc-x)]) for x,c in groups[0].items())
 return Fraction(num,den)
