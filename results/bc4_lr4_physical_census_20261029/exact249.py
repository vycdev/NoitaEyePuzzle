"""Integer boundary decisions for the frozen descriptive corner/triple/onset."""
from collections import Counter
from itertools import combinations
OPEN=[24,24,24,5,9,5,20,20,20]
def numerators(S):
 counts=[Counter(s[o:]) for s,o in zip(S,OPEN)];ns=[len(s)-o for s,o in zip(S,OPEN)];N=sum(ns);tot=sum(counts,Counter());bn=83*sum(v*v for v in tot.values())-N*N
 cn=2*sum((83*counts[i][v]-ns[i])*(83*counts[j][v]-ns[j]) for i,j in combinations(range(9),2) for v in range(83))
 return bn,N,cn,83*N

def predicates(bn,bd,cn,cd,s2,early):
 corner=1000*bn>=110904*bd and s2<=66
 triple=corner and 10000000*cn>=325091324*cd
 return dict(corner=corner,triple=triple,onset_corner=bool(triple and s2 and 1000*early<=227*s2),onset_exact=bool(triple and s2 and 66*early<=15*s2))
