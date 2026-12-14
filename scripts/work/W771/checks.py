"""W771 check (i): swap sampler (N1) and Gibbs sampler (N3) against exact enumeration on toy structures."""
import itertools
import json
import random
import sys
from collections import Counter
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w771lib as L


def toy(seed):
    rng = random.Random(seed)
    K = 5
    while True:
        rows = []
        for p in range(3):
            r = [90 + p, 66, 5]
            for c in range(3, 8 + (p == 2)):
                v = rng.randrange(K)
                while v == r[-1]:
                    v = rng.randrange(K)
                r.append(v)
            rows.append(r)
        rows[1][3:5] = rows[0][3:5]  # shared opening c3-c4
        if rows[1][5] == rows[0][5]:
            continue
        rows[1][7] = rows[0][7]  # window copy at c7
        if seed % 2:
            rows[2][3] = rows[0][3]  # three-way opening at c3 for odd toys
            if rows[2][4] == rows[0][4]:
                continue
        if any(r[i] == r[i + 1] for r in rows for i in range(len(r) - 1)):
            continue
        return rows


def chi2_p(obs, n, k):
    exp = n / k
    x2 = sum((o - exp) ** 2 / exp for o in obs)
    # survival of chi-square with k-1 df via Wilson-Hilferty
    df = k - 1
    z = ((x2 / df) ** (1 / 3) - (1 - 2 / (9 * df))) / (2 / (9 * df)) ** 0.5
    from math import erfc, sqrt
    return 0.5 * erfc(z / sqrt(2)), x2


def run_toy(seed, m=40000, sweeps=200):
    rows = toy(seed)
    win = {(0, 1): (6, 7)}
    S = L.Structure(rows, windows=win, start=lambda p, q: 2, atlas=None, maxlag=2)
    # exact enumeration of valid arrangements (swap null): distinct permutations inside each unit
    base = S.val.copy()
    unit_perms = [sorted(set(itertools.permutations(base[u].tolist()))) for u in S.units]
    valid = []
    for combo in itertools.product(*unit_perms):
        v = base.copy()
        for u, pv in zip(S.units, combo):
            v[u] = pv
        if L.valid(S, v):
            S2 = L.Structure(L.rows_from(S, v), windows=win, start=lambda p, q: 2, atlas=None, maxlag=2)
            assert S2.ns == S.ns and all(S2.slot[p] == S.slot[p] for p in range(3)), 'structure changed'
            valid.append(tuple(v.tolist()))
    rng = np.random.default_rng(seed)
    V = L.with_dummy(base, m)
    L.swap_sweeps(S, V, sweeps, rng, beta=3.0)
    V = V[L.violations(S, V) == 0]
    vshare = len(V) / m
    got = Counter(map(tuple, V[:, :-1].tolist()))
    assert set(got) <= set(valid), 'sampler left the valid set'
    p_swap, x2 = chi2_p([got[v] for v in valid], len(V), len(valid))
    # Gibbs (N3): exact enumeration of all labelings of free slots over a reduced alphabet is too big for K=83;
    # use the same structure with K=7 values to test the sampler logic
    K = 4
    rows_g = [r[:6] for r in rows[:2]] + [rows[2][:5]]
    Sg = L.Structure(rows_g, windows={}, start=lambda p, q: 2, atlas=None, maxlag=1)
    assert len(Sg.free) <= 10, len(Sg.free)
    S, base = Sg, Sg.val.copy()
    free = S.free.tolist()
    allv = []
    for combo in itertools.product(range(K), repeat=len(free)):
        v = base.copy()
        v[free] = combo
        if L.valid(S, v):
            allv.append(tuple(v.tolist()))
    V = L.with_dummy(base, m)
    L.gibbs_sweeps(S, V, 30, rng, K=K)
    got3 = Counter(map(tuple, V[:, :-1].tolist()))
    assert set(got3) <= set(allv)
    p_g, x2g = chi2_p([got3[v] for v in allv], m, len(allv))
    return dict(seed=seed, n_valid_swap=len(valid), valid_share=round(vshare, 3), p_swap=p_swap,
                n_valid_gibbs=len(allv), p_gibbs=p_g)


if __name__ == '__main__':
    out = [run_toy(s) for s in (1, 2, 3, 4)]
    for o in out:
        print(o)
    ok = all(o['p_swap'] > 1e-3 and o['p_gibbs'] > 1e-3 for o in out)
    print('PASS' if ok else 'FAIL')
    json.dump(dict(toys=out, passed=ok), open(L.OUT / 'checks_toy.json', 'w'), indent=1)
