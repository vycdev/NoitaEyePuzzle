"""Exact pair-local costs. Run from repository root with python3 -B."""
import sys
import json
from pathlib import Path
from collections import Counter
from time import perf_counter
sys.path.insert(0, 'scripts/work/W499')
from screen import atlas, offsets, shape, GEAR

OUT = Path('results/work/W512')


def solve(s, delta, n=83):
    # Labels in s are first-occurrence IDs. Try increasing slack above
    # the unconstrained lower bound. Global translation fixes X[0] = 0.
    k = max(s)+1
    counts = [Counter() for _ in range(k)]
    for c, d in zip(s, delta):
        counts[c][d] += 1
    peaks = [max(h.values()) for h in counts]
    lb = len(s)-sum(peaks)
    X, Y = [], []

    def extend(c, slack):
        if c == k:
            return True
        for d in sorted(counts[c], key=counts[c].get, reverse=True):
            penalty = peaks[c]-counts[c][d]
            if penalty > slack:
                break
            if place(c, d, slack-penalty):
                return True
        if peaks[c] <= slack:
            for d in range(n):
                if d not in counts[c] and place(c, d, slack-peaks[c]):
                    return True
        return False

    def place(c, d, left):
        for x in range(n if c else 1):
            y = (x+d) % n
            if x in X or y in Y:
                continue
            X.append(x)
            Y.append(y)
            if extend(c+1, left):
                return True
            X.pop()
            Y.pop()
        return False

    for slack in range(sum(peaks)+1):
        if extend(0, slack):
            edits = [i for i,c in enumerate(s) if (Y[c]-X[c])%n != delta[i]]
            assert len(edits) == lb+slack
            return dict(bound=lb, cost=len(edits), X=X, Y=Y, edits=edits)
    raise AssertionError('no chart')


def prices(s, gap):
    wheel = offsets(len(s))
    for p in range(17):
        q = (p+gap)%17
        delta = [(b-a)%83 for a,b in zip(wheel[p],wheel[q])]
        yield dict(p=p, q=q, **solve(s,delta))


def main():
    start = perf_counter()
    legs = iter(atlas())
    rows = []
    for pid, m, a, x in legs:
        other, n, b, y = next(legs)
        assert pid == other and shape(x) == shape(y)
        cells = list(prices(shape(x), b-a))
        best = min(cells,key=lambda t:t['cost'])
        assert all(t['cost']==t['bound'] for t in cells)
        rows.append(dict(id=pid, bodies=[m,n], starts=[a,b], width=len(x),
                         gap=b-a, cells=cells, best=best['p']))
        print(pid,m,a,n,b,len(x),len(set(x)),b-a,(b-a)%17,best['cost'],
              [t['p'] for t in cells if t['cost']==best['cost']],best['edits'])
    assert len(rows)==18
    (OUT/'prices.json').write_text(json.dumps(rows, separators=(',',':'))+'\n')
    print(perf_counter()-start)


if __name__ == '__main__':
    main()
