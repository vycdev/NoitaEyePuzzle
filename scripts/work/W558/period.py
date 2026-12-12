"""Aggregate lower bounds using only sums, never estimating a keyword or deck."""
import time, json
from itertools import combinations, permutations
from functools import lru_cache
import returns as U
import trial as T
import replay as R


@lru_cache(None)
def options(k):
    return [sorted(U.sums(k,d)) for d in range(len(k))]


@lru_cache(None)
def conflict(b,lo,hi,z,m,S):
    return int(all(((m-1)*b+(1-2*b)*v-z)%m not in S for v in range(lo,hi+1)))


def costs(xs,k,b,r,S,m):
    L=len(k)
    total=sum(k)
    tables={p:dict.fromkeys(options(k)[p[1]-p[0]],0) for p in combinations(range(L),2)}
    fixed=0
    for x in xs:
        for i,j in U.pairs(x):
            a,c=(i if r else j)%L,(j+1)%L
            turns=(j+1)//L-(i if r else j)//L
            lo,hi=(0,j-i-1) if r else (len(set(x[i+1:j])),)*2
            z=turns*total
            if a==c:
                fixed+=conflict(b,lo,hi,z,m,S)
            else:
                table=tables[min(a,c),max(a,c)]
                for s in table:
                    table[s]+=conflict(b,lo,hi,z+(s if a<c else -s),m,S)
    return fixed,tables


def audit_costs(xs,k,b,r,S,m):
    # Work in residues. Split by elapsed duration then complement wrapping tails.
    n=len(k)
    w=sum(k)
    tables={(u,v):{z:0 for z in U.possible(k,v-u)} for u in range(n) for v in range(u+1,n)}
    fixed=0
    for x in xs:
        for j,c in enumerate(x):
            if c not in x[:j]:
                continue
            gap=x[j-1::-1].index(c)+1
            prev=x[j-gap+1:j]
            if r:
                dt=gap+1
                indices=range(m-gap,m) if b else range(gap)
            else:
                dt=1
                distinct=len(dict.fromkeys(prev))
                indices=[m-1-distinct if b else distinct]
            full,rem=divmod(dt,n)
            good={(p-y-full*w)%m for p in indices for y in S}
            if rem==0:
                fixed+=int(0 not in good)
                continue
            end=(j+1)%n
            start=(end-rem)%n
            if start<end:
                pairs=tables[start,end]
                for z in pairs:
                    pairs[z]+=int(z%m not in good)
            else:
                pairs=tables[end,start]
                for z in pairs:
                    pairs[z]+=int((w-z)%m not in good)
    return fixed,tables


def triangles(tables,L):
    basic={e:min(v.values()) for e,v in tables.items()}
    gains=[]
    for a,d,c in combinations(range(L),3):
        edges=((a,d),(d,c),(a,c))
        f,g,h=[tables[e] for e in edges]
        base=sum(basic[e] for e in edges)
        best=min(v+w+h[t+u] for t,v in f.items() for u,w in g.items() if t+u in h)
        if best>base:
            gains.append((best-base,edges))
    used=set()
    extra=[]
    for gain,edges in sorted(gains,key=lambda p:(-p[0],p[1])):
        if used.isdisjoint(edges):
            used.update(edges)
            extra.append([gain,edges])
    return sum(basic.values()),extra


def verify_triangles(tables,chosen):
    consumed=set()
    cost=0
    for gain,edges in chosen:
        e,f,g=edges
        assert e[0]==g[0] and e[1]==f[0] and f[1]==g[1]
        assert consumed.isdisjoint(edges)
        consumed.update(edges)
        a,b,c=[tables[x] for x in edges]
        v=min(w+a[t]+b[z-t] for z,w in c.items() for t in a if z-t in b)
        assert v==gain+sum(min(tables[x].values()) for x in edges)
        cost+=v
    return cost+sum(min(v.values()) for e,v in tables.items() if e not in consumed)


def bound(xs,k,b,r,S,m=83):
    S=frozenset(S)
    fixed,tables=costs(xs,k,b,r,S,m)
    assert (fixed,tables)==audit_costs(xs,k,b,r,S,m)
    pair,extra=triangles(tables,len(k))
    result=pair+sum(q[0] for q in extra)
    assert result==verify_triangles(tables,extra)
    return [fixed,fixed+pair,fixed+result,extra]


def tiny():
    n=0
    # Seven cards, four shifts, all orders of the list and period.
    k=(1,1,2,4)
    x=[0,2,3,0,4,0,5,6,1,2,6,3,6,2,5,2,4,1,2,6,5]
    S={0,1,2}
    checks=[]
    for b in (0,1):
        for r in (0,1):
            v=bound([x],k,b,r,S,7)[2]
            actual=len(x)
            for deck in permutations(range(7)):
                for key in sorted(set(permutations(k))):
                    d=list(deck)
                    off=0
                    for t,c in enumerate(x):
                        z=key[t%len(k)]
                        off+=int((d.index(c)-z)%7 not in S)
                        d.remove(c)
                        d.insert(6*b,c)
                        if r:
                            d=d[z:]+d[:z]
                    assert off>=v
                    actual=min(actual,off)
                    n+=1
            checks.append([v,actual])
    return n,checks


def main():
    start=time.monotonic()
    report={'tiny':tiny(),'settings':[]}
    print(report)
    xs=R.inputs()
    for h,(key,e,r) in enumerate(T.menu(T.KEYS)):
        b=int(e=='back')
        k=tuple(map(T.A.index,key))
        plants=[T.cipher(p[:135],key,e,r,encrypt=True) for p in T.verse()]
        assert bound(plants,k,b,r,U.SETS[0])[2]==0
        row=[]
        for S in U.SETS:
            joint=bound(xs,k,b,r,S)
            parts=[bound([x],k,b,r,S)[2] for x in xs]
            row.append([joint,parts])
        print(h,[(v[:3],sum(parts),min(parts)) for v,parts in row])
        report['settings'].append(row)
    report['seconds']=time.monotonic()-start
    print(report['seconds'])
    (T.DEST/'period.json').write_text(json.dumps(report)+'\n')

if __name__=='__main__':
    main()
