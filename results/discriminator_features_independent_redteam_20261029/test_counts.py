"""Hand-counted sufficient-statistic carriers for the incomplete draft."""
from fractions import Fraction
from partial import extract_pts
L=(98,102,117,101,136,123,118,119,113)
O=(24,24,24,5,9,5,20,20,20)
S=[[0]*n for n in L]
a,t=extract_pts(S)
assert a['P.max_run']==0 and all(a[f'P.lagbin_{i:02}']==0 for i in range(15))
assert all(a[f'T.pooled_cat{i}']==0 for i in range(5))
assert a['S.lag1']==1 and a['S.collision']==1 and a['S.entropy']==0
assert a['S.label_count_bin0']==Fraction(82,83) and a['S.label_count_bin7']==Fraction(1,83)
expected=sum((n-o-3)*(n-o-4)//2 for n,o in zip(L,O))
assert a['S.context3_opportunities']==expected==a['S.context3_consistent_pairs']
assert a['S.context3_consistency']==1 and a['S.context3_has_opportunity']==1
for drop in range(9):
 b,u=extract_pts(S,drop)
 assert b['S.context3_opportunities']==expected-(L[drop]-O[drop]-3)*(L[drop]-O[drop]-4)//2
# Three equal contexts, followers 4,4,5: three pairs, one matching pair.
T=[list(range(n)) for n in L]
T[0][O[0]:O[0]+12]=[1,2,3,4,1,2,3,4,1,2,3,5]
# Context values elsewhere can overlap, so enumerate all contexts independently.
a,t=extract_pts(T)
opp=eq=0
for i,s in enumerate(T):
 for j in range(O[i],len(s)-3):
  for k in range(j+1,len(s)-3):
   if s[j:j+3]==s[k:k+3]:opp+=1;eq+=s[j+3]==s[k+3]
assert (a['S.context3_opportunities'],a['S.context3_consistent_pairs'])==(opp,eq)
print('all-equal and context enumerations pass; omission counts checked 9/9')
