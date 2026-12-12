"""Palette impossibility through common-position constraints. Never assign a chart."""
from itertools import combinations, permutations
from random import Random
import time
import json
from bounds import PALETTES
from screen import A, ARMS, OUT, books, data, LENGTHS


def observations(rows, arm):
    u,v,f = ARMS[arm]
    groups = [[] for _ in A]
    for row in rows:
        s = last = 0
        for t,c in enumerate(row):
            s = (s+A.index(u[t%len(u)]))%83
            groups[c].append((s+A.index(v[t%len(v)])+f*last)%83)
            last = c
    return groups


def matrix(groups, palette):
    forbidden = [int(c not in palette) for c in A]
    return [[sum(forbidden[y-h] for h in hs) for y in range(83)] for hs in groups]


def interval(masks):
    n = len(masks)
    best = 0
    doubled = masks*2
    for start in range(n):
        union = 0
        for length in range(1,n+1):
            union |= doubled[start+length-1]
            count = bin(union).count('1')
            if n-count<=best:
                break
            best = max(best,length-count)
    return best


def bounds(cost):
    n = len(cost)
    edge = [0]*n
    levels = [[] for _ in range(max(map(max,cost))+1)]
    for i,row in enumerate(cost):
        for j,c in enumerate(row):
            levels[c].append((i,j))
    singleton = hall = 0
    isolated = 0
    for pairs in levels[:-1]:
        for i,j in pairs:
            edge[j] |= 1<<i
            isolated |= 1<<i
        base = max(n-bin(isolated).count('1'),edge.count(0))
        singleton += base
        hall += max(base,interval(edge))
    return [sum(map(min,cost)),singleton,hall]


def controls():
    rng = Random(513)
    for n in range(2,8):
        for _ in range(20):
            costs = [[rng.randrange(6) for _ in range(n)] for _ in range(n)]
            a,b,c = bounds(costs)
            assert a<=b<=c<=min(sum(costs[i][j] for i,j in enumerate(perm))
                                for perm in permutations(range(n)))
    for arm in range(6):
        for book in books():
            order = list(range(83))
            rng.shuffle(order)
            u,v,f = ARMS[arm]
            rows = []
            offset = 0
            for n in LENGTHS:
                row = []
                step = 0
                for t,ch in enumerate(book[offset:offset+n-1]):
                    step += ord(u[t%len(u)])-65
                    j = A.index(ch)+step+ord(v[t%len(v)])-65
                    row.append(order[(j+(row[-1] if f and row else 0))%83])
                rows.append(row)
                offset += n-1
            for palette in PALETTES:
                assert bounds(matrix(observations(rows,arm),palette))==[0,0,0]


def main():
    start = time.perf_counter()
    controls()
    packet = data()[2]
    stats = []
    for arm in range(6):
        stats.append([])
        for palette in PALETTES:
            allpanels = bounds(matrix(observations(packet,arm),palette))
            triples = [bounds(matrix(observations(rows,arm),palette))
                       for rows in combinations(packet,3)]
            stats[-1].append([allpanels,list(map(min,zip(*triples)))])
        print(arm,stats[-1],time.perf_counter()-start,flush=True)
    (OUT/'chart.json').write_text(json.dumps(stats)+'\n')


if __name__=='__main__':
    main()
