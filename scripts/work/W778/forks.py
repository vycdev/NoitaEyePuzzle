"""Batch 47 edit controls. Two-row marginal of independent random injections."""
import time
from itertools import product

import numpy as np
from common import DK, SPEC, READ, L, W, LANG, HIST, rng, output


def outputs(g, a, b, h, bits, n):
    m = 1 if h == 'H1' else int(h[-1])
    last = -1
    x, y = [], []
    for t, (u, v) in enumerate(zip(a, b)):
        i = g.randrange(n)
        if last >= max(0, t-m):
            j = g.randrange(n)
        elif u == v:
            j = i
        else:
            j = g.randrange(n-1)
            j += j >= i
        if bits[u] != bits[v]:
            last = t
        x.append(i)
        y.append(j)
    return x, y


def encode(spec, ranks):
    dn, f, st = spec
    if not dn:
        return ranks
    B = DK[dn]
    if f.startswith('c'):
        prev = 5 if st == 3 else B[0]
        pos = L.inv(B)
        result = []
        for y in ranks:
            prev = B[y + (y >= pos[prev])]
            result.append(prev)
        return result
    return W.enc_machine(B, ranks, f, [50, 66, 5][:st])[st:]


def trial(h, lang, k):
    bk = L.book(lang)
    A = len(L.ALPHA[lang])
    g = rng('fork', h, lang, k)
    n = 20 + k + 60
    vals = np.empty((2000, len(READ)), int)
    for i in range(len(vals)):
        s = g.randrange(len(bk)-n)
        a = bk[s:s+n]
        b = a[:]
        for j in range(20, 20+k):
            v = g.randrange(A-1)
            b[j] = v + (v >= a[j])
        bits = list(range(A)) if h == 'H1' else [g.randrange(2) for _ in range(A)]
        rank = {r: outputs(g, a, b, h, bits, r) for r in (82, 83)}
        for j, spec in enumerate(SPEC.values()):
            d, f, st = spec
            u, v = rank[82 if d else 83]
            x = encode(spec, u)
            y = encode(spec, v)
            assert x[:20] == y[:20] and x[20] != y[20]
            vals[i, j] = L.x_q(x, y, 4)
            if i < 10:
                assert vals[i, j] == next((w for w in range(1, 41)
                                          if x[20+w:24+w] == y[20+w:24+w]), 41)
                if d:
                    for m, r in [(x, u), (y, v)]:
                        msg = [50, 66, 5][:st] + m
                        rec = W.y_sd(DK[d], msg, st) if f.startswith('c') else W.y_machine(DK[d], msg, f)
                        assert rec == (r, None)
    return {name: [float(np.median(v)), int((v<=4).sum()), int((v>40).sum())]
            for name, v in zip(READ, vals.T)}


if __name__ == '__main__':
    t0 = time.perf_counter()
    rows = {}
    for h, lang, k in product(HIST, LANG, range(1, 5)):
        key = f'{h}/{lang}/{k}'
        rows[key] = trial(h, lang, k)
        print(key, round(time.perf_counter()-t0, 2), flush=True)
    output('forks', dict(n=2000, fields=['median', 'le4', 'censored'], cells=rows, seconds=time.perf_counter()-t0))
