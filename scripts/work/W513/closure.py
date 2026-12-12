"""Path consistency without branching. Store only aggregate closure sizes."""
import json
import time
from edges import edges
from screen import OUT, books, data, forward, LENGTHS, A, B
from bounds import PALETTES

ALL = frozenset(range(83))
NONZERO = ALL-{0}


def domains(rows,arm):
    rel = [[frozenset([0]) if i==j else ALL if 83 in (i,j) else NONZERO
            for j in range(84)] for i in range(84)]
    for (i,j),cost in edges(rows,arm,PALETTES[-1]).items():
        rel[i][j] = frozenset(k for k,c in enumerate(cost) if not c)
        rel[j][i] = frozenset(-x%83 for x in rel[i][j])
    return rel


def close(initial,sync):
    r = [row[:] for row in initial]
    n = len(r)
    sizes = []
    while True:
        sizes.append(sum(len(r[i][j]) for i in range(n) for j in range(i)))
        dest = [row[:] for row in r] if sync else r
        changed = False
        for k in (range(n) if sync else reversed(range(n))):
            for i in range(n):
                if i==k:
                    continue
                a = r[i][k]
                for j in range(i):
                    b = r[k][j]
                    # Two subsets with combined cardinality >83 have every sum.
                    if j==k or len(a)+len(b)>83:
                        continue
                    old = dest[i][j]
                    if sync:
                        new = old.intersection((x+y)%83 for x in a for y in b)
                    else:
                        new = frozenset(z for z in old if any((z-x)%83 in b for x in a))
                    if not new:
                        return None,sizes
                    if new!=old:
                        changed = True
                        dest[i][j] = new
                        dest[j][i] = frozenset(-x%83 for x in new)
        if not changed:
            return dest,sizes
        r = dest


def main():
    start = time.perf_counter()
    bad = [[frozenset([0 if i==j else 1 if i<j else 82]) for j in range(3)] for i in range(3)]
    for sync in (True,False):
        assert close(bad,sync)[0] is None
    result = {}
    for arm in (1,3,5):
        for book in books():
            offset = 0
            rows = []
            for n in LENGTHS:
                row = []
                z = 0
                for c in forward(book[offset:offset+n-1],arm-1):
                    z = (z+B.index(A[c]))%83
                    row.append(A.index(B[z]))
                rows.append(row)
                offset += n-1
            r = domains(rows,arm)
            left,_ = close(r,True)
            right,_ = close(r,False)
            assert left==right and left is not None
            y = [B.index(c) for c in A]+[0]
            assert all((y[j]-y[i])%83 in left[i][j] for i in range(84) for j in range(84))
        r = domains(data()[2],arm)
        assert all(all(row) for row in r)
        a,s = close(r,True)
        b,t = close(r,False)
        assert a==b
        result[arm] = [a is not None,s,t]
    print(result,time.perf_counter()-start)
    (OUT/'closure.json').write_text(json.dumps(result)+'\n')


if __name__=='__main__':
    main()
