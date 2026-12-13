"""Common header cutoffs. The last occurrence of an edge determines its survival."""
from collections import Counter
import time
from bank import graph, degrees, SIZES, color, complete
from check import read_csv
from run import save


def bounds(packet, end):
    latest = {}
    for b in packet:
        for i in range(len(b)-1):
            e = frozenset(b[i:i+2])
            latest[e] = max(i,latest.get(e,-1))
    out = []
    for t in range(end+1):
        active = Counter(v for e,i in latest.items() if i>=t for v in e)
        d = degrees(graph(packet,t))
        assert [active[x] for x in range(83)] == d
        out.append(max(d))
    return out


if __name__ == '__main__':
    start = time.perf_counter()
    assert bounds([[1,0,2,0,3,0,1]],6) == [3,3,3,2,2,1,0]
    packet = [r[1:] for r in read_csv()]
    d = bounds(packet,97)
    print(d)
    proofs = {}
    for k in SIZES:
        t = next(i for i,v in enumerate(d) if v <= k)
        c = color(graph(packet,t),k)
        bank = complete(c['classes'],83,True)
        assert all(sum(x==y for x,y in enumerate(row))==1 and
                   all(row[row[x]]==x for x in range(83)) for row in bank)
        assert all(any(row[x]==y and row[y]==x for row in bank)
                   for b in packet for x,y in zip(b[t:],b[t+1:]))
        proofs[k] = dict(start=t, **c)
        print(k,t)
    save('header',dict(bounds=d,proofs=proofs))
    print('total',time.perf_counter()-start)
