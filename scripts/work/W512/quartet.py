"""Simultaneous local pair and common-template bounds in the 28-cell quartet."""
from time import perf_counter
from itertools import product, combinations
import json
from price import OUT, atlas, offsets, shape
from wheelcheck import wheel


def witness(s,ws,phases,twice,match):
    # Align all four inputs on the first visit and choose the
    # template increment independently on each of the three revisits.
    sites=[[] for _ in ws]
    template=[None]*len(s)
    for c in range(max(s)+1):
        first=s.index(c)
        u=next(x for x in range(83) if all((x+w[first])%83 not in leg for w,leg in zip(ws,sites)))
        template[first]=u
        for w,leg in zip(ws,sites):
            leg.append((u+w[first])%83)
    for (i,j),delta in zip(twice,match):
        template[j]=(template[i]+delta)%83
    sources=[]
    for p,leg in zip(phases,sites):
        assert len(set(leg))==len(leg)
        source=[r.index(leg[c]) for c,r in zip(s,wheel(p,len(s),83))]
        assert all(r[x]==leg[c] for x,c,r in zip(source,s,wheel(p,len(s),83)))
        sources.append(source)
    def distance(x,y):
        return sum(a!=b for a,b in zip(x,y))
    return dict(sites=sites,template=template,prices=[distance(x,template) for x in sources],
                pairs=[distance(x,y) for x,y in combinations(sources,2)])


def lower_by_deletions(phases,twice):
    # Enumerate feasible subsets of the eight independent visits per
    # repeated class. A leg with both visits retained forces the same
    # template difference as every other unedited leg.
    disks=[list(wheel(p,28,83)) for p in phases]
    costs={(0,0,0,0)}
    for i,j in twice:
        local=set()
        for bits in range(256):
            pinned={D[j].index(D[i][0]) for t,D in enumerate(disks) if not (bits>>(2*t))&3}
            if len(pinned)<=1:
                local.add(tuple(bin((bits>>(2*t))&3).count('1') for t in range(4)))
        costs={tuple(a+b for a,b in zip(x,y)) for x,y in product(costs,local)}
    return min((max(z),sum(z)) for z in costs),min(map(sum,costs))


def main():
    start=perf_counter()
    spans={('E3',62),('E4',71),('W4',74),('E5',72)}
    legs={(m,a):shape(x) for pid,m,a,x in atlas() if (m,a) in spans and len(x)==28}
    assert set(legs)==spans and len(set(legs.values()))==1
    s=next(iter(legs.values()))
    twice=[(i,j) for i,j in combinations(range(28),2) if s[i]==s[j]]
    assert len(twice)==3 and max(map(s.count,s))==2
    W=offsets(28)
    rows=[]
    for h in range(17):
        phases=[(h+a)%17 for m,a in sorted(spans)]
        ws=[W[p] for p in phases]
        increments=[[(w[i]-w[j])%83 for w in ws] for i,j in twice]
        pair_lb=[sum(z[a]!=z[b] for z in increments) for a,b in combinations(range(4),2)]
        choices=[]
        for match in product(*[sorted(set(z)) for z in increments]):
            costs=[sum(d!=z[t] for d,z in zip(match,increments)) for t in range(4)]
            choices.append((max(costs),sum(costs),match))
        peak,total,match=min(choices)
        low,other_peak,other=min((b,a,z) for a,b,z in choices)
        assert lower_by_deletions(phases,twice)==((peak,total),low)
        A=witness(s,ws,phases,twice,match)
        B=witness(s,ws,phases,twice,other)
        assert A['pairs']==B['pairs']==pair_lb
        assert (max(A['prices']),sum(A['prices']))==(peak,total)
        assert (sum(B['prices']),max(B['prices']))==(low,other_peak)
        rows.append(dict(h=h,pair_max=max(pair_lb),peak=peak,total=total,low=low,minimax=A,minsum=B))
        print(h,max(pair_lb),peak,total,low,A['prices'])
    sec=perf_counter()-start
    print(twice,sec)
    (OUT/'quartet.json').write_text(json.dumps(dict(spans=sorted(spans),twice=twice,rows=rows,seconds=sec))+'\n')


if __name__=='__main__':
    main()
