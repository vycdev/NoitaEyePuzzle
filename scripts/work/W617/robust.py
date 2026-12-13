"""Coordinate-weight certificates for BF endpoint deletion."""
from collections import defaultdict
from math import gcd
from collections import Counter
import itertools
import time
from marker import MENU, data, save


def paths(packet,d):
    buckets = defaultdict(list)
    for i,p in enumerate(packet):
        for t,x in enumerate(p):
            k = t-8+int(d[t%4])
            if k>=0:
                buckets[p[k]].append((x,(i,k),(i,t)))
    tree = defaultdict(lambda:defaultdict(set))
    for group in buckets.values():
        for x,a,b in group:
            for y,c,e in group:
                if x!=y:
                    tree[x][y].add(tuple(sorted({a,b,c,e})))
    # Independent by label occurrence and queue simulation
    outgoing = defaultdict(list)
    for i,row in enumerate(packet):
        q = [None]*7
        for t,y in enumerate(row):
            h = q[int(d[t%4])-1]
            if h is not None:
                outgoing[y].append((row[h],(i,h),(i,t)))
            q = q[1:]+[t]
    for x,L in outgoing.items():
        check = {}
        for y,R in outgoing.items():
            if x!=y:
                pairs = {tuple(sorted(set(a[1:]+b[1:]))) for a in L for b in R if a[0]==b[0]}
                if pairs:
                    check[y] = pairs
        assert tree[x]==check
    return tree,buckets


def subset(group):
    used = set()
    for path in sorted(group,key=lambda p:(len(p),p)):
        if used.isdisjoint(path):
            used.update(path)
            yield path


def cutoff(weights,target):
    for j,w in enumerate(sorted(weights.values(),reverse=True)):
        target -= w
        if target<=0:
            return j+1
    raise AssertionError()


def lower(tree,width,packing):
    groups = []
    base = 1
    for x,g in tree.items():
        if len(g)>=width:
            sets = [list(subset(p)) if packing else list(p) for p in g.values()]
            for p in sets:
                base = base*len(p)//gcd(base,len(p))
            groups.append((len(g)+1-width,x,sets))
    scores,combined = [],Counter()
    target = 0
    for need,x,sets in sorted(groups,reverse=True):
        weights = Counter()
        for paths0 in sets:
            for path in paths0:
                for pos in path:
                    weights[pos] += base//len(paths0)
        combined.update(weights)
        target += need*base
        scores.append([x,need,cutoff(weights,need*base),cutoff(combined,target)])
    return max([0]+[max(s[2:]) for s in scores]),scores


def lost(tree,buckets,drop):
    links = defaultdict(set)
    for group in buckets.values():
        active = {y for y,a,b in group if a not in drop and b not in drop}
        for v in active:
            links[v].update(active-{v})
    return {x:len(g)-len(links[x]) for x,g in tree.items() if len(links[x])!=len(g)}


def verify(tree,buckets,positions,tiny=False):
    # All witnesses of a lost endpoint must contain the removed coordinate.
    singles = defaultdict(Counter)
    for x,g in tree.items():
        for group in g.values():
            for pos in set.intersection(*map(set,group)):
                singles[pos][x] += 1
    for pos in positions:
        assert singles[pos]==lost(tree,buckets,{pos})
    if tiny:
        for i,j in itertools.combinations(positions,2):
            drop = {i,j}
            expected = {x:sum(all(not drop.isdisjoint(p) for p in ps) for ps in g.values())
                        for x,g in tree.items()}
            assert lost(tree,buckets,drop)=={x:k for x,k in expected.items() if k}
            if all(len(g)+1-expected[x]<=3 for x,g in tree.items()):
                assert max(lower(tree,3,k)[0] for k in (0,1))<=2


def main():
    start = time.perf_counter()
    for j,(_,_,d) in enumerate(MENU[:24]):
        p = [(i*i+i*j+i//3)%7 for i in range(18)]
        tree,buckets = paths([p],d)
        verify(tree,buckets,[(0,t) for t in range(18)],True)
    packet = data()[2]
    rows = []
    for _,_,d in MENU[:24]:
        tree,buckets = paths(packet,d)
        verify(tree,buckets,[(i,t) for i,p in enumerate(packet) for t in range(len(p))])
        counts = Counter(y for g in buckets.values() for y,a,b in g)
        assert len(counts)==83
        xcost = sum(sorted(counts.values())[:24])
        rows.append([d,xcost,*[lower(tree,59,k) for k in (0,1)]])
    save('robust.json',rows)
    print('printed',rows[0][1],rows[0][2][0],rows[0][3][0])
    print('all min',min(r[1] for r in rows),min(max(r[2][0],r[3][0]) for r in rows))
    print('time',time.perf_counter()-start)


if __name__=='__main__':
    main()
