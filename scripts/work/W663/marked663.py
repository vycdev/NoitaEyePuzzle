"""First three binomial moments of the number of repeated directed edge types."""
from collections import Counter
from functools import lru_cache
from itertools import product, permutations, combinations
from math import comb, factorial as fac, prod
from fractions import Fraction


def motifs(k):
    # Ordered k-tuples of distinct non-loop edges modulo first-appearance names.
    def grow(seq,n):
        if len(seq)==2*k:
            yield tuple(zip(seq[::2],seq[1::2]))
            return
        for a in range(n+1):
            if len(seq)%2 and (seq[-1]==a or
                    (seq[-1],a) in zip(seq[::2],seq[1::2])): continue
            yield from grow(seq+[a],max(n,a+1))
    yield from grow([],0)


def assign(types,needed):
    # Number of injections of motif vertices into real ranks grouped by
    # multiplicity and by equality to the forbidden left boundary.
    remaining=types.copy()
    def grow(t,q):
        if len(t)==len(needed):
            yield t,q
            return
        for pair in types:
            if pair[0]<needed[len(t)] or not remaining[pair]:continue
            factor=remaining[pair]
            remaining[pair]-=1
            yield from grow(t+(pair,),q*factor)
            remaining[pair]+=1
    yield from grow((),1)


def match(i,o,k):
    return comb(i,k)*comb(o,k)*fac(k) if k>=0 else 0


def cycles(edges,weights):
    for k in (2,3):
        for ids in combinations(range(len(edges)),k):
            a,b=zip(*(edges[j] for j in ids))
            if len(set(a))==k and set(a)==set(b):
                yield set(a),prod(weights[j] for j in ids)


def joins(edges,weights):
    n=max(max(e) for e in edges)+1
    I=[0]*n
    O=[0]*n
    for (a,b),m in zip(edges,weights):
        I[b]+=m
        O[a]+=m
    if max(I+O)>4: return
    loops=list(cycles(edges,weights))
    # Count partial bijections joining arrivals to departures. Inclusion-
    # exclusion on closed components cancels cycle covers sharing a vertex
    # by switching two successors there. At most three edge types remain,
    # hence at most one vertex-simple directed cycle per surviving cover.
    for J in product(*(range(min(i,o)+1) for i,o in zip(I,O))):
        ways=prod(map(match,I,O,J))
        for loop,factor in loops:
            ways-=factor*prod(match(i-(v in loop),o-(v in loop),j-(v in loop))
                              for v,(i,o,j) in enumerate(zip(I,O,J)))
        assert ways>=0
        used=tuple(i+o-j for i,o,j in zip(I,O,J))
        if ways and max(used)<=4:
            yield used,tuple(I),ways


@lru_cache(None)
def poly(profile):
    # Each tuple is (original multiplicity, used in marked paths).
    if not profile: return (1,)
    p=poly(profile[:-1])
    c,u=profile[-1]
    result=[0]*(len(p)+c)
    for d in range(max(1,u),c+1):
        m=(-1)**(c-d)*comb(c-1,d-1)*fac(c)//fac(d-u)
        for j,t in enumerate(p):
            result[j+d]+=m*t
    return tuple(result)


@lru_cache(None)
def compressed(profile,left,marks):
    # There are B blocks after gluing all labelled marked arcs. Among
    # them d_L - incoming_L start with L. Exclude these from first place.
    p=poly(profile)
    c,u,inc=left
    total=0
    for d in range(max(int(c>0),u),c+1):
        m=(-1)**(c-d)*comb(max(0,c-1),max(0,d-1))*fac(c)//fac(d-u)
        for j,t in enumerate(p):
            if t:
                B=j+d-marks
                assert B>0 and B>=d-inc
                total+=m*t*(B-d+inc)*fac(B-1)
    # Individual join patterns can have signed weight after run compression.
    return total


def moment(counts,L,k):
    types=Counter((c,x==L) for x,c in counts.items())
    den=prod(map(fac,counts.values()))*fac(k)
    total=Fraction(0)
    for edges in motifs(k):
        for weights in product(range(2,max(counts.values())+1),repeat=k):
            marks=sum(weights)
            if marks>=sum(counts.values()):continue
            coeff=prod((-1)**m*(m-1) for m in weights)
            subtotal=0
            for used,inc,ways in joins(edges,weights):
                if sum(used)>sum(counts.values()):continue
                for template,q in assign(types,used):
                    unused=types-Counter(template)
                    rest=[(c,0) for c,special in unused.elements() if not special]
                    left=(counts[L],0,0)
                    for (c,special),u,i in zip(template,used,inc):
                        if special: left=c,u,i
                        else: rest.append((c,u))
                    subtotal+=q*ways*compressed(tuple(sorted(rest)),left,marks)
            total+=Fraction(subtotal*coeff,prod(map(fac,weights)))
    total/=den
    assert total.denominator==1 and total>=0
    return int(total)


def audit():
    from fragments663 import literal
    n=0
    for s in ('001122','0000112','00112233','00011122','00001111','000111222','000011122'):
        for L in (None,'0','1','2'):
            h=literal(s,[(len(s),L,None)])
            for k in range(1,4):
                t=moment(Counter(s),L,k)
                assert t==sum(comb(a,k)*v for a,v in h.items()),(s,L,k,h,t)
                n+=1
    return n
