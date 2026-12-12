"""Two arbitrary swaps and one moved letter. Both comparisons keep clocks."""
from collections import Counter
from itertools import combinations
from time import perf_counter
import json
from price import OUT, atlas, offsets, shape
from gaps import graph, merge, wheel, verify, omissions
from shift import BASE, fusion


def cycles(w):
    for a,b,c in combinations(range(w),3):
        yield (a,b,c),[(a,b),(b,c),(c,a)]
        yield (a,b,c),[(a,c),(c,b),(b,a)]
    for a,b,c,d in combinations(range(w),4):
        for x,y,z in [(b,c,d),(c,b,d),(d,b,c)]:
            yield (a,b,c,d),[(a,x),(x,a),(y,z),(z,y)]


def census(s,d,stats):
    w,k=len(s),max(s)+1
    W=offsets(w)
    packed=[sum(W[p][i]*BASE**p for p in range(17)) for i in range(w)]
    disks=[list(wheel(p,w,83)) for p in range(17)]
    conflicts=[]
    for p in range(17):
        q=(p+d)%17
        conflicts.append([(i,j) for i,j in combinations(range(w),2) if s[i]==s[j] and
                          (W[q][j]-W[p][j]-W[q][i]+W[p][i])%83])
    def test(p,pairs):
        q=(p+d)%17
        L,H=disks[p],disks[q]
        edges=[(s[i],s[j]+k,W[q][j]-W[p][i]) for i,j in pairs]
        sol=graph(edges,k,83,stats)
        assert bool(sol)==merge([(s[i],s[j]+k,L[i].index(0)-H[j].index(0)) for i,j in pairs],k,83)
        if sol:
            verify(s,k,L,H,sol,pairs)
        return sol

    counts=[0]*17
    first={}
    bits=[1<<(17*p+(p+d)%17) for p in range(17)]
    for support,changes in cycles(w):
        stats['permutations']+=1
        pairs=[(i,i) for i in range(w) if i not in support]+changes
        mask=fusion(s,pairs,packed)
        for p,c in enumerate(conflicts):
            if any(i not in support and j not in support for i,j in c):
                assert not mask&bits[p]
                continue
            stats['unpruned_cells']+=1
            sol=test(p,pairs)
            assert bool(sol)==bool(mask&bits[p])
            if sol:
                counts[p]+=1
                first.setdefault(p,[changes,sol])

    moving=[None]*17
    for distance in range(1,w-2):
        for i in range(1,w-1-distance):
            for u,v in [(i,i+distance),(i+distance,i)]:
                pairs=omissions(w,u,v)+[(u,v)]
                mask=fusion(s,pairs,packed)
                for p in range(17):
                    if moving[p]:
                        continue
                    stats['moves']+=1
                    sol=test(p,pairs)
                    assert bool(sol)==bool(mask&bits[p])
                    if sol:
                        moving[p]=[distance,u,v,sol]
    return dict(counts=counts,first=first,moving=moving)


def main():
    start=perf_counter()
    legs=iter(atlas())
    stats=Counter()
    data={}
    for pid,m,a,x in legs:
        _,n,b,y=next(legs)
        if pid in ('P03','P09','P18'):
            z=census(shape(x),b-a,stats)
            print(pid,z['counts'],[t[:3] if t else None for t in z['moving']],perf_counter()-start,flush=True)
            data[pid]=z
    data.update(stats=stats,seconds=perf_counter()-start)
    print(stats)
    (OUT/'moves.json').write_text(json.dumps(data,separators=(',',':'))+'\n')


if __name__=='__main__':
    main()
