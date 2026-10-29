"""Independent synthetic return and frequency recount with rational thresholds."""
from fractions import Fraction
from collections import Counter
OPEN=(24,24,24,5,9,5,20,20,20)

def onset(b, s2, c6, e8):
 return b>=Fraction(110904,1000) and s2<=66 and c6>=Fraction(325091324,10000000) and e8 is not None and e8<=Fraction(227,1000)

def score(S):
 counts=[Counter(s[o:]) for s,o in zip(S,OPEN)]
 ns=[sum(c.values()) for c in counts]; N=sum(ns)
 total=sum(counts,Counter())
 b=Fraction(83*sum(x*x for x in total.values())-N*N,N)
 cross=sum(Fraction(2)*(counts[i][a]-Fraction(ns[i],83))*(counts[j][a]-Fraction(ns[j],83)) for i in range(len(S)) for j in range(i+1,len(S)) for a in range(83))
 c6=83*cross/N
 lag=[0]*64;opp=[0]*64
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,z=S[i],S[j];n=min(len(a),len(z));d=next((t for t in range(n) if a[t]!=z[t]),n)
   if not 0<d<n:continue
   for distance in range(1,65):
    if d+distance<n:
     opp[distance-1]+=1;lag[distance-1]+=a[d+distance]==z[d+distance]
 s2=sum(lag[:32]);e8=Fraction(sum(lag[:8]),s2) if s2 else None
 flag=onset(b,s2,c6,e8)
 return {'b':b,'C6':c6,'S2':s2,'E8':e8,'lag':lag,'opp':opp,'onset':flag}
