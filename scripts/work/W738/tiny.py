"""Control (a): tiny exhaustive comparison of the W738 search against direct enumeration."""
import json
import sys
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from random import Random

import w738lib as L


def planted(rng, m, q, lag, npan, length):
    nl = m // 2 if q == 2 else (m - 1) // 3 + 1
    g = rng.choice(list(L.groupings(m, q))) if m <= 6 else None
    if g is None:  # m=7 ternary: build directly
        ranks = list(range(m)); rng.shuffle(ranks)
        Lr = [0] * m; Tr = [0] * m
        tri = ranks[:3]; quart = ranks[3:]
        for r, t in zip(tri, rng.sample([0, 1, 2], 3)):
            Lr[r], Tr[r] = 0, t
        qt = [0, 1, 2, rng.randrange(3)]; rng.shuffle(qt)
        for r, t in zip(quart, qt):
            Lr[r], Tr[r] = 1, t
        g = (Lr, Tr)
    Lr, Tr = g
    P = [rng.randrange(2) for _ in range(nl)]
    H = [rng.randrange(q) for _ in range(2 * nl)]
    k = [rng.randrange(q) for _ in range(length)]
    by = {}
    for r in range(m):
        by.setdefault((Lr[r], Tr[r]), []).append(r)
    y = []
    for p in range(npan):
        n = length - rng.randrange(3)
        letters = [rng.randrange(nl) for _ in range(n)]
        z = []
        for t in range(n):
            if t < 2:
                tag = rng.randrange(q)
            else:
                tag = (k[t - 2] + H[P[letters[t - lag]] * nl + letters[t - 3 + lag]]) % q
            # find the spelling of (letter, tag); the quartet may lack nothing; triples have all tags
            opts = by.get((letters[t], tag))
            if not opts:
                return None
            z.append(rng.choice(opts))
        # Re-derive letters from ranks for history consistency (ranks of same letter share P,H)
        y.append(z)
    return y


def one(args):
    seed, m, q, lag, kind = args
    rng = Random(seed)
    npan = 2 + seed % 3
    length = 4 + seed % 5 if q == 2 else 4 + seed % 4
    if kind == 'planted':
        y = None
        while y is None:
            y = planted(rng, m, q, lag, npan, length)
    else:
        y = [[rng.randrange(m) for _ in range(length - rng.randrange(2))] for _ in range(npan)]
        if seed % 4 == 0:
            y[1] = y[0][:]
    truth = L.brute(y, q, lag, m)
    a = L.solve(y, q, lag, audit=0, m=m, cap=10**6, secs=60)
    b = L.solve(y, q, lag, audit=1, m=m, cap=10**6, secs=60)
    return dict(seed=seed, m=m, q=q, lag=lag, kind=kind, truth=truth, primary=a, audit=b)


def main():
    jobs = []
    s = 7380
    for m, q in ((4, 2), (6, 2), (4, 3), (7, 3)):
        n = 24 if m < 7 else 10
        for i in range(n):
            for lag in (1, 2):
                jobs.append((s, m, q, lag, 'planted' if i % 2 else 'random'))
                s += 1
    with ProcessPoolExecutor(24) as ex:
        res = list(ex.map(one, jobs))
    c = Counter()
    bad = []
    for r in res:
        a, b = r['primary'], r['audit']
        same = all(a[k] == b[k] for k in ('status', 'nodes', 'closed', 'leaves', 'digest'))
        c['same_traversal'] += same
        c[('truth_feasible' if r['truth'] else 'truth_infeasible') + '/' + a['status']] += 1
        if r['truth'] and a['status'] == 'no':
            bad.append(r)
        if (not r['truth']) and a['status'] == 'open':
            bad.append(r)
        if not same:
            bad.append(r)
    out = dict(cases=len(res), counts={str(k): v for k, v in c.items()}, bad=bad)
    print(json.dumps(out['counts']), len(bad))
    json.dump(out, open('tiny_out.json', 'w'))


if __name__ == '__main__':
    main()
