"""Preserve local bijections under two panel-level suffix randomizations."""
from collections import Counter, defaultdict
from itertools import combinations
from random import Random
from time import perf_counter
import screen as sc


def prepare(rr):
    membership = defaultdict(set)
    for r in rr:
        membership[r.edge].add(r.w)
    edges = sc.unique(rr)
    info = [(r.a[0],r.x,r.b[0],r.y,r.last) for r in edges]
    chart = [(r.a[0],r.b[0],r.b[1]-r.a[1]) for r in edges]
    kind = {}
    for i,j in combinations(range(len(edges)),2):
        a,b = edges[i],edges[j]
        if membership[a.edge]&membership[b.edge]:
            k = 0
        elif chart[i]==chart[j]:
            k = 1
        elif set(a.edge)&set(b.edge):
            k = 2
        else:
            k = 3 + int(len({p[0] for p in a.edge+b.edge})==4)
        kind[i,j] = k
    return edges,info,kind


def score(packet,maps,details=None):
    edges,info,kind = packet
    last_n = 0
    early_same = late_same = 0
    by_pair = {}
    source = [0]*83
    for i,(a,x,b,y,last) in enumerate(info):
        u,v = maps[a][x],maps[b][y]
        source[u]+=1
        last_n+=last
        if u==v:
            if last:
                late_same+=1
            else:
                early_same+=1
        else:
            by_pair.setdefault(83*u+v,[]).append(i)
    collisions = [0]*5
    cross = panels = universal = 0
    mult = []
    for key,sites in by_pair.items():
        mult.append(len(sites))
        if len(sites)<2:
            continue
        kinds = [kind[p] for p in combinations(sites,2)]
        for k in kinds:
            collisions[k]+=1
        if max(kinds)>=3:
            cross+=1
            panels+=int(max(kinds)==4)
            if details is not None:
                details['recurrent'].append(dict(pair=divmod(key,83),edges=[edges[i].edge for i in sites],
                                                 kinds=kinds,source_n=source[key//83]))
            if len(sites)==source[key//83]:
                for n in range(len(sites),max(1,universal),-1):
                    if any(max(kind[p] for p in combinations(c,2))>=3 and
                           len({v for j in c for v in edges[j].edge})==2*n
                           for c in combinations(sites,n)):
                        universal=n
                        break
    if details is not None:
        details['collisions']=collisions
        details['total_changes']=len(by_pair)
        details['chart_count']=len({(r.a[0],r.b[0],r.b[1]-r.a[1]) for r in edges})
    # Numerator of late mismatch rate minus early mismatch rate.
    gap = early_same*last_n-late_same*(len(edges)-last_n)
    return (cross,panels,universal,gap,early_same+late_same,sum(sorted(mult)[-3:]))


def strata(values,mode):
    if mode=='quartile':
        return [sc.bins(values)]*9
    groups = []
    for i in range(9):
        counts = Counter(v for (panel,k),v in values.items() if i==panel and k>=24)
        g = defaultdict(list)
        for x,n in sorted(counts.items()):
            g[n].append(x)
        groups.append(list(g.values()))
    return groups


def reshuffle(v,groups,rng):
    # Independent uniform maps given no double at join. Condition all three
    # jointly on preserving divergence, rather than preferring panel 0.
    while True:
        maps = []
        for i,pools in enumerate(groups):
            while True:
                m = list(range(83))
                for g in pools:
                    shuffled = g.copy()
                    rng.shuffle(shuffled)
                    for x,y in zip(g,shuffled):
                        m[x]=y
                if m[v[i,24]]!=v[i,23]:
                    break
            maps.append(m)
        if len({maps[i][v[i,24]] for i in range(3)})==3:
            return maps


def check(values,maps,layouts,mode):
    new = {(i,k):x if k<24 else maps[i][x] for (i,k),x in values.items()}
    for i,m in enumerate(maps):
        assert sorted(m)==list(range(83))
        if mode=='exact':
            assert Counter(x for (j,k),x in values.items() if i==j)==Counter(x for (j,k),x in new.items() if i==j)
    assert all(new.get((i,k-1))!=x for (i,k),x in new.items())
    assert len({new[i,24] for i in range(3)})==3
    for layout in layouts.values():
        for i,s,j,t,n in layout:
            a = [new[i,s+k] for k in range(n)]
            b = [new[j,t+k] for k in range(n)]
            assert len(set(a))==len(set(b))==len(set(zip(a,b)))


def main():
    start = perf_counter()
    v,layouts = sc.inputs()
    packets = {tag:prepare(sc.rows(v,l)) for tag,l in layouts.items()}
    out = {}
    names = ['recurrent','four_panels','universal','gap','identities','top3_n']
    for tag,p in packets.items():
        d = dict(recurrent=[])
        obs = score(p,[range(83)]*9,d)
        out[tag]=dict(details=d,observed=obs)
        print(tag,obs,d,flush=True)
    for idx,mode in enumerate(('quartile','exact')):
        rng = Random(458000+idx)
        groups = strata(v,mode)
        hist = {tag:[Counter() for _ in names] for tag in packets}
        for it in range(9999):
            maps = reshuffle(v,groups,rng)
            if it<32:
                check(v,maps,layouts,mode)
            for tag,p in packets.items():
                for h,x in zip(hist[tag],score(p,maps)):
                    h[x]+=1
        for tag in packets:
            out[tag][mode]={}
            for k,name in enumerate(names):
                d = sc.mc(hist[tag][k],out[tag]['observed'][k])
                if k<4:
                    d['adjusted']=min(1,8*d['p'])
                else:
                    d = {key:d[key] for key in ('observed','mean','histogram')}
                out[tag][mode][name]=d
                print(tag,mode,name,{a:b for a,b in d.items() if a!='histogram'},flush=True)
    sc.save('recurrence.json',out,start)


if __name__=='__main__':
    main()
