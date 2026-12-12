"""Finite conditional lower bounds for the held zero-count atom."""
from replay import *
from itertools import permutations, product
def bound(b,free,cut,v):
    # b includes any fixed placements of 66, or we charge all free 66 to later
    c=Counter(b[j] for j in free)
    h=sum(j<cut for j in free)
    l=len(free)-h-c[66]
    t=c[v]
    # fixed neighbors forbid v at a later site
    blocked=sum(any(0<=k<len(b) and k not in free and b[k]==v for k in (j-1,j+1))
                for j in free if j>=cut)
    penalty=sum(sorted((n for a,n in c.items() if a not in (v,66)),reverse=True)[:2])
    series=[Fraction(1)]
    for k in range(1,min(h,t)+1):
        choices=l-(t-k)-2*t-blocked-penalty
        if choices<=0: return Fraction(0)
        series.append(series[-1]*Fraction((h-k+1)*(t-k+1),k*choices))
    return 1/sum(series)
def tiny():
    trials=positive=0
    for vals in [(1,2,3,4,5,6,7,8),(1,1,2,3,4,5,6,7),(1,2,2,3,4,5,6,7)]:
        for seam in [(1,3,4),(2,66,2),(66,1,3)]:
            counts=[Counter() for _ in range(4)]
            for r in set(permutations(vals)):
                b=[seam[0],*r[:3],seam[1],*r[3:],seam[2]]
                if all(a!=c for a,c in zip(b,b[1:])):
                    for k,c in enumerate(counts): c[b[1:k+2].count(1)]+=1
            for k,c in enumerate(counts):
                q=bound(b,[1,2,3,5,6,7,8,9],k+2,1)
                assert q<=Fraction(c[0],sum(c.values()))
                trials+=1; positive+=q>0
    return trials,positive
if __name__=='__main__':
    data={}
    for v in candidates:
        qs=[bound(bodies[i],D[i],cuts[i],v) for i in G[1]]
        data[v]=[list(map(str,qs)),str(math.prod(qs)),float(math.prod(qs))]
    print(sorted(data.items(),key=lambda z:z[1][-1])[:5],data[64],data[60])
    tests=tiny()
    print(tests)
    (out/'bounds.json').write_text(json.dumps(dict(bounds=data,tiny=tests)))
