"""Independent step 342 scalar measurements. Synthetic carriers only."""
from collections import Counter
from fractions import Fraction
from itertools import combinations
import math

OPEN = (24,24,24,5,9,5,20,20,20)
EDGES = ((0,4),(4,8),(8,16),(16,32))

def chi(values, k):
    c=Counter(values); n=sum(c.values())
    return Fraction(k*sum(v*v for v in c.values())-n*n,n) if n else None

def ranks(values):
    ordered=sorted(range(len(values)),key=values.__getitem__); result=[0]*len(values); i=0
    while i<len(ordered):
        j=i+1
        while j<len(ordered) and values[ordered[j]]==values[ordered[i]]: j+=1
        for index in ordered[i:j]: result[index]=Fraction(i+j-1,2)
        i=j
    return result

def measure(S,H):
    if len(S)!=9: raise ValueError('nine messages required')
    mask=[set(range(n)) for n in OPEN]; trimmed=[set(x) for x in mask]
    for h in H:
        for msg,start,end in ((h['i'],h['start'],h['end']),(h['j'],h['other_start'],h['other_end'])):
            trimmed[msg].update(range(start,end))
    def items(m): return (v for i,s in enumerate(S) for t,v in enumerate(s) if t not in m[i])
    def pairs(m): return ((s[t],s[t+1]) for i,s in enumerate(S) for t in range(len(s)-1) if t not in m[i] and t+1 not in m[i])
    counts=[Counter(s[n:]) for s,n in zip(S,OPEN)]
    e=[sum(counts[i][a] for i in (0,2,4,6,8)) for a in range(83)]
    w=[sum(counts[i][a] for i in (1,3,5,7)) for a in range(83)]
    a,b=ranks(e),ranks(w); center=Fraction(41)
    xx=sum((v-center)**2 for v in a); yy=sum((v-center)**2 for v in b)
    rho=float(sum((x-center)*(y-center) for x,y in zip(a,b)))/math.sqrt(float(xx*yy)) if xx and yy else None
    hits=[0]*32; opp=[0]*32
    for u,v in combinations(S,2):
        lim=min(len(u),len(v)); d=next((i for i in range(lim) if u[i]!=v[i]),lim)
        if d==0 or d==lim: continue
        for lag in range(1,min(32,lim-d-1)+1):
            opp[lag-1]+=1; hits[lag-1]+=int(u[d+lag]==v[d+lag])
    c=[sum(hits[a:b]) for a,b in EDGES]; o=[sum(opp[a:b]) for a,b in EDGES]; n=sum(c)
    marginal=[None]*4
    if n and all(o):
        x=(2.5,6.5,12.5,24.5); y=[math.log((h+.5)/q) for h,q in zip(c,o)]
        meanx=sum(t*z for t,z in zip(o,x))/sum(o); meany=sum(t*z for t,z in zip(o,y))/sum(o)
        slope=sum(t*(z-meanx)*(v-meany) for t,z,v in zip(o,x,y))/sum(t*(z-meanx)**2 for t,z in zip(o,x))
        near=Fraction(sum(c[1:3]),sum(o[1:3])); plateau=Fraction(sum(c[1:]),sum(o[1:])); late=Fraction(c[3],o[3]); early=Fraction(c[0],o[0])
        ratio=None if not plateau or not near else (math.inf if not late and early else None if not late else early/plateau/(late/near))
        marginal=[Fraction(c[0],n),Fraction(c[3],n),slope,ratio]
    return dict(flatness=chi((v for s in S for v in s),83),b=chi(items(mask),83),bc=chi(items(trimmed),83),T_b=chi(pairs(mask),6806),T_bc=chi(pairs(trimmed),6806),EW_b=rho,F_early=marginal[0],F_late=marginal[1],log_rate_slope=marginal[2],R_early_over_R_flat=marginal[3],counts=c,opportunities=o)
