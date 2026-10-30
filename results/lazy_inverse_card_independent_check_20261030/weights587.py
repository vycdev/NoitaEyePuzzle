"""Second derivation of m=1 TC recipe mass, direct normalized legal draws."""
from fractions import Fraction as Q
import itertools as it,math
C=Q(7836693,500000000)
def weight(p,S,R,chosen):
 n,a,f=p['n'],p['a'],p['f'];unread=[x for x in range(n) if x not in R];total=Q(0)
 for rem in it.combinations(unread,f-a):
  group=set(R)|set(rem);other=set(range(n))-group
  cross=sum(S[x] in other for x in group)
  shuffle=(C**cross)*((1-C)**(min(f,n-f)-cross)*Q(math.factorial(cross),math.factorial(f)*math.factorial(n-f)*math.perm(max(f,n-f),cross)))
  factor=shuffle/(math.comb(n,a)*math.comb(n-a,f-a))
  pairmass={}
  for x,y in it.combinations(range(n),2):
   if (x in group)!=(y in group):pairmass[x,y]=C*Q(n,f*(n-f))/n
   else:pairmass[x,y]=Q(2,n*((f if x in group else n-f)-1))*(1-C)
  for j,pair in enumerate(chosen):
   eligible=[]
   for xy,v in pairmass.items():
    d=list(S);x,y=xy;d[x],d[y]=d[y],d[x]
    if R[j] not in [d[z] for z in R]:eligible.append(v)
   factor*=pairmass[tuple(pair)]/sum(eligible,Q())
  total+=factor
 return total
