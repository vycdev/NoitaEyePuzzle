"""Oriented difference bounds. No assignment to chart variables."""
from itertools import combinations
import json
import random
import time
from screen import OUT, data, A, books, LENGTHS, forward
from bounds import PALETTES
from audit import KEY, carrier


def edges(rows,arm,palette):
    costs = {}
    check = {}
    for c in rows:
        last = 83
        zero = forward('A'*len(c),arm-1)
        for t,x in enumerate(c):
            h = KEY.index(A[zero[t]])
            if last==x:
                # The exact book control may double. Its forced difference is zero.
                assert A[-h] in palette
                continue
            edge = tuple(sorted([last,x]))
            sign = 1 if last<x else -1
            if edge not in costs:
                costs[edge] = [0 if 83 in edge else 10000]+[0]*82
                check[edge] = [0 if 83 in edge else 10000]+[0]*82
            for d in range(83):
                costs[edge][d] += A[(sign*d-h)%83] not in palette
            if arm==1:
                s = 32*(t//3)+(4,28,32)[t%3]+(10,13,14,22,4,17)[t%6]
            elif arm==3:
                s = 80*(t//6)+(10,23,37,59,63,80)[t%6]+(4,24,4)[t%3]
            else:
                s = ord('TREBLEEYEKNOWER'[t%15])-65
            for i,ch in enumerate(A):
                if ch not in palette:
                    check[edge][((i+s) if x>last else -(i+s))%83] += 1
            last = x
    assert costs==check
    return costs


def cycle(a,b,c):
    # a+b=c. Verify by sets of differences at each cost.
    n = len(a)
    floor = min(a)+min(b)+min(c)
    def layers(row):
        return {v:[i for i,x in enumerate(row) if x==v] for v in sorted(set(row))}
    la,lb,lc = map(layers,(a,b,c))
    best = 10000
    for u,xs in la.items():
        for v,ys in lb.items():
            for w,zs in lc.items():
                if u+v+w>=best:
                    break
                if len(xs)+len(ys)>n or any((z-x)%n in ys for z in zs for x in xs):
                    best = u+v+w
    if best==floor:
        # A second zero check scans the opposite pair.
        assert any(c[(i+j)%n]==min(c) for i in la[min(a)] for j in lb[min(b)])
    else:
        assert best==min(a[i]+b[j]+c[(i+j)%n] for i in range(n) for j in range(n))
    return best-floor


def measure(costs):
    base = sum(min(a) for a in costs.values())
    gains = []
    count = 0
    for a,b,c in combinations(range(84),3):
        triangle = ((a,b),(b,c),(a,c))
        if all(e in costs for e in triangle):
            count += 1
            gain = cycle(*(costs[e] for e in triangle))
            if gain:
                gains.append((-gain,triangle))
    used = set()
    extra = 0
    for delta,tri in sorted(gains):
        if not used.intersection(tri):
            extra -= delta
            used.update(tri)
    return [len(costs),count,base,len(gains),len(used)//3,base+extra]


def main():
    start = time.perf_counter()
    rng = random.Random(513)
    for n in range(3,10):
        for _ in range(40):
            a,b,c = [[rng.randrange(6) for i in range(n)] for _ in range(3)]
            ref = min(a[(y-x)%n]+b[(z-y)%n]+c[(z-x)%n]
                      for x in range(n) for y in range(n) for z in range(n))
            assert ref==cycle(a,b,c)+min(a)+min(b)+min(c)
    for arm in (1,3,5):
        for book in books():
            wire = list(range(83))
            rng.shuffle(wire)
            offset = 0
            rows = []
            for n in LENGTHS:
                row = []
                z = 0
                for c in forward(book[offset:offset+n-1],arm-1):
                    delta = KEY.index(A[c])
                    z = (z+delta)%83
                    row.append(wire[z])
                rows.append(row)
                offset += n-1
            assert measure(edges(rows,arm,A[:30]))[-1]==0
    raw,chart = carrier()
    rows = [[chart.index(x) for x in line[2:]] for line in raw]
    assert rows==data()[2]
    assert all(x!=y for r in rows for x,y in zip(r,r[1:]))
    stats = {arm:[measure(edges(rows,arm,p)) for p in PALETTES] for arm in (1,3,5)}
    print(stats,time.perf_counter()-start)
    (OUT/'edges.json').write_text(json.dumps(stats)+'\n')


if __name__=='__main__':
    main()
