"""When 2m equals minimum occurrence loss, every erased edge must be useful."""
from collections import Counter
from margins import split
from bank import graph
from check import read_csv


def tight(packet,t,k,budget):
    g = graph(packet,t)
    h,inner,_ = split(g,83,k)
    inner.sort(key=g.get)
    singles = sum(g[e]==1 for e in inner)
    where = {}
    seq = {}
    for j,b in enumerate(packet):
        for i in range(t,len(b)-1):
            e = tuple(sorted(b[i:i+2]))
            where.setdefault(e,set()).add((j,i))
            seq[j,i] = e
    needs = h.copy()
    selected = []
    stats = Counter()
    viable = []
    # Necessary test. Pair each forced internal occurrence with a neighboring
    # forced occurrence or a singleton external edge from an unmet vertex.
    def pair(forced,used,chosen):
        if not forced:
            stats['paired'] += 1
            viable.append((selected.copy(),chosen.copy(),needs.copy()))
            return
        j,i = min(forced)
        forced.remove((j,i))
        for pos in [(j,i-1),(j,i+1)]:
            if pos not in seq or pos in used:
                continue
            e = seq[pos]
            chosen.append((j,max(i,pos[1])))
            if pos in forced:
                pair(forced-{pos}, used|{pos,(j,i)},chosen)
            elif g[e] == 1 and len(h.keys() & set(e))==1:
                v, = h.keys() & set(e)
                if needs[v]>0:
                    needs[v] -= 1
                    pair(forced,used|{pos,(j,i)},chosen)
                    needs[v] += 1
            chosen.pop()
        forced.add((j,i))

    def visit(i,cost):
        # Only a unit-cost internal type can save a unit relative
        # to paying each remaining high endpoint separately.
        residual = sum(max(0,x) for x in needs.values())
        if cost + residual - max(0,singles-i) > budget:
            return
        if i==len(inner):
            if cost+sum(max(0,x) for x in needs.values()) <= budget:
                assert cost+sum(max(0,x) for x in needs.values()) == budget
                stats['minsets'] += 1
                stats.setdefault('sets',[]).append(selected.copy())
                pair(set().union(*(where[e] for e in selected)),set(),[])
            return
        visit(i+1,cost)
        e = inner[i]
        selected.append(e)
        for v in e:
            needs[v] -= 1
        visit(i+1,cost+g[e])
        for v in e:
            needs[v] += 1
        selected.pop()
    visit(0,0)
    return dict(stats),viable


if __name__ == '__main__':
    packet = [r[1:] for r in read_csv()]
    for t in (0,1):
        stats, viable = tight(packet,t,26,16)
        print(t,stats['minsets'],len(viable))
