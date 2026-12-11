"""Conditional pooled-chart conflict locations given every local equality pattern."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from random import Random
from time import perf_counter

import screen as sc
from work.W086.replay import physical_panels


def scheme(stretches,p):
    intervals = sorted({(s,t) for s,t in stretches if not any(
        u<=s and t<=v and (u,v)!=(s,t) for u,v in stretches)})
    groups = {}
    bags = []
    for s,t in intervals:
        bag = defaultdict(set)
        for k in range(s,t):
            bag[p[k]].add(k)
        for sites in bag.values():
            union = set(sites)
            for k in sites:
                union.update(groups.get(k,()))
            for k in union:
                groups[k] = union
        bags.append(set(range(s,t)))
    nodes = []
    for sites in sorted(set(tuple(sorted(g)) for g in groups.values())):
        seen = [j for j,bag in enumerate(bags) if bag.intersection(sites)]
        assert seen==list(range(min(seen),max(seen)+1))
        nodes.append((min(seen),max(seen),sites))
    nodes.sort()
    index = {k:i for i,(_,_,sites) in enumerate(nodes) for k in sites}
    # Each overlapping pair of classes must have distinct names.
    active = []
    release = []
    for i,(a,b,sites) in enumerate(nodes):
        expired = [j for j in active if nodes[j][1]<a]
        active = [j for j in active if nodes[j][1]>=a]
        assert len({p[nodes[j][2][0]] for j in active+[i]})==len(active)+1
        release.append((expired,len(active)))
        active.append(i)
    return index,nodes,release,len({p[k] for k in groups})


def sampler(release,n,q=None):
    # Restricted growth sequences. A new class gets the next name, with
    # multiplicity n-used. Inactive existing names each have weight one.
    @lru_cache(None)
    def ways(i,used):
        if q is not None and (used>q or used+len(release)-i<q):
            return 0
        if i==len(release):
            return int(q is None or q==used)
        old = used-release[i][1]
        assert old>=0
        return (old*ways(i+1,used) if old else 0)+((n-used)*ways(i+1,used+1) if used<n else 0)

    size = ways(0,0)
    assert size>0
    if q is None:
        prod = 1
        for expired,active in release:
            prod*=n-active
        assert prod==size
    table = []
    for i,(expired,active) in enumerate(release):
        row = {}
        for used in range(active,min(n,i)+1):
            # Some unreachable states have too few used names for the next clique.
            if used<max((step[1]+1 for step in release[:i]),default=0):
                continue
            total = ways(i,used)
            if total:
                old_weight = ways(i+1,used) if used>active else 0
                row[used]=(total,(used-active)*old_weight,old_weight)
        table.append((expired,row))

    def draw(rng):
        labels = []
        free = []
        used = 0
        for expired,row in table:
            for j in expired:
                free.append(labels[j])
            total,split,weight = row[used]
            if not split:
                x = used
                used+=1
            else:
                r = rng.randrange(total)
                if r<split:
                    k = r//weight
                    x = free[k]
                    free[k] = free[-1]
                    free.pop()
                else:
                    x = used
                    used+=1
            labels.append(x)
        assert q is None or used==q
        return labels
    return size,draw


def tiny():
    rng = Random(455)
    audits = []
    for p,legs in [([0,1,2,1,0,2],[(0,3),(1,4),(3,6)]),
                   ([0,1,0,2,1,3],[(0,3),(2,5),(4,6)]),
                   ([0,1,2,3,1,2],[(0,2),(2,5),(4,6)])]:
        ix,nodes,rel,q = scheme(legs,p)
        for goal in (None,q):
            legal = set()
            for word in product(range(4),repeat=len(p)):
                if goal and len(set(word))!=goal:
                    continue
                if all((word[i]==word[j])==(p[i]==p[j]) for s,t in legs for i,j in combinations(range(s,t),2)):
                    legal.add(word)
            n,draw = sampler(rel,4,goal)
            assert n==len(legal)
            for _ in range(256):
                sample = draw(rng)
                assert tuple(sample[ix[i]] for i in range(len(p))) in legal
            audits.append(n)
    return audits


def cover(conflicts):
    # Pick one exception from either end of each incompatible pair.
    candidates = {frozenset(c) for c in product(*conflicts)}
    minimum = min(map(len,candidates))
    best = [sorted(c) for c in candidates if len(c)==minimum]
    return dict(minimum=minimum,n=len(best),example=min(best))


def analyze(panels,layout):
    legs = defaultdict(set)
    charts = defaultdict(dict)
    for i,s,j,t,n in layout:
        legs[i].add((s,s+n))
        legs[j].add((t,t+n))
        c = charts[i,j,t-s]
        for k in range(n):
            c[s+k] = min(c.get(s+k,1),Fraction(k+1,n))
    models = {i:scheme(legs[i],panels[i]) for i in (6,7,8)}
    saved = json.loads((sc.OUT/'censor.json').read_text())['original']['alignments']
    observed = {}
    comparisons = []
    for (i,j,d),frac in sorted(charts.items()):
        errors = set()
        left,right = defaultdict(list),defaultdict(list)
        for k in frac:
            left[panels[i][k]].append(k)
            right[panels[j][k+d]].append(k)
        for buckets,other,offset in [(left,panels[j],d),(right,panels[i],0)]:
            for positions in buckets.values():
                for a,b in combinations(sorted(positions),2):
                    if other[a+offset]!=other[b+offset]:
                        errors.add((a,b))
        printed = next(g for g in saved if g['chart']==[i,j,d])
        assert errors=={tuple(sorted([a[0][1],b[0][1]])) for a,b in printed['conflicts']}
        if not errors:
            assert any(s<=min(frac) and t>max(frac) for s,t in legs[i])
            continue
        first = min(max(frac[a],frac[b]) for a,b in errors)
        early = [(a,b) for a,b in sorted(errors) if max(frac[a],frac[b])<=Fraction(3,4)]
        observed[str((i,j,d))] = dict(clashes=sorted(errors),early=early,threshold=str(first),
                                     exceptions=cover(sorted(errors)),early_exceptions=cover(early))
        keep = []
        for a,b in combinations(sorted(frac),2):
            # If both pairs must differ on their own panels or both must agree,
            # they cannot clash on any random draw.
            keys = []
            status = []
            for h,u,v in [(i,a,b),(j,a+d,b+d)]:
                ix,nodes,_,_ = models[h]
                x,y = ix[u],ix[v]
                keys.extend([x,y])
                status.append(1 if x==y else 0 if max(nodes[x][0],nodes[y][0])<=min(nodes[x][1],nodes[y][1]) else None)
            if status[0] is not None and status[0]==status[1]:
                continue
            keep.append((*keys,max(frac[a],frac[b])<=Fraction(3,4)))
        comparisons.append((i,j,keep))
    assert len(comparisons)==3
    return models,observed,comparisons


def sample(models,observed,comparisons,conditioned):
    rng = Random(490000+int(conditioned))
    goal = [len(d['clashes']) for d in observed.values()]
    target = sum(len(d['early']) for d in observed.values())
    draws = {}
    sizes = {}
    for panel,(ix,nodes,steps,q) in models.items():
        size,draw = sampler(steps,83,q if conditioned else None)
        sizes[panel]=str(size)
        draws[panel]=draw
    counts,matched,vector = Counter(),Counter(),Counter()
    for iteration in range(199999):
        maps = {i:draw(rng) for i,draw in draws.items()}
        if iteration<100:
            for i,(_,nodes,_,_) in models.items():
                for a,b in combinations(range(len(nodes)),2):
                    if maps[i][a]==maps[i][b]:
                        assert nodes[a][1]<nodes[b][0]
        total = []
        early = 0
        for i,j,keep in comparisons:
            a,b = maps[i],maps[j]
            n = 0
            for x,y,u,v,flag in keep:
                if (a[x]==a[y])!=(b[u]==b[v]):
                    n+=1
                    early+=flag
            total.append(n)
        counts[sum(total)]+=1
        if sum(total)==sum(goal):
            matched[early]+=1
            if total==goal:
                vector[early]+=1
    def grade(hist):
        n = sum(hist.values())
        p = (1+sum(v for k,v in hist.items() if k<=target))/(1+n)
        return dict(n=n,hist=dict(sorted(hist.items())),p=p,adjusted=min(1,4*p))
    return dict(sizes=sizes,all_counts=dict(sorted(counts.items())),by_total=grade(matched),by_vector=grade(vector))


def main():
    start = perf_counter()
    toy = tiny()
    panels = [[z[-1] for z in tiles[1:]] for tiles in physical_panels().values()]
    layout = json.loads(sc.OLD.read_text())['windows']
    models,observed,comparisons = analyze(panels,layout)
    report = dict(tiny=toy,observed=observed,comparisons=[len(z) for i,j,z in comparisons],
                  nodes_and_distinct={i:[len(nodes),q] for i,(_,nodes,_,q) in models.items()})
    print(report,flush=True)
    for key in ('uniform','distinct'):
        report[key]=sample(models,observed,comparisons,key=='distinct')
        print(key,report[key]['by_total'],report[key]['by_vector'],flush=True)
    sc.save('clashes.json',report,start)


if __name__=='__main__':
    main()
