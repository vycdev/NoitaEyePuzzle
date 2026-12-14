"""Non-target packets for W778. Header controls are run after synthetic checks."""
import time
from collections import Counter

import numpy as np
from common import X, N, L, DK, E, SPRE, n773, rng, grid, score, output, READ, TMP


def validate(pack, fixed):
    assert [r[0] for r in pack] == [r[0] for r in E]
    assert all(all(x != y for x, y in zip(r[1:], r[2:])) for r in pack)
    assert all(L.first_diff(pack[p], pack[q]) == s + 1 for (p, q), s in SPRE.items())
    if fixed:
        assert all(a[:3] == b[:3] and Counter(a) == Counter(b) for a, b in zip(pack, E))
        for (p, q), (a, b) in L.WINDOWS.items():
            assert all((pack[p][c] == pack[q][c]) == (E[p][c] == E[q][c]) for c in range(a, b+1))


def base():
    t0 = time.perf_counter()
    res, arrays = {}, {}
    for typ, n, gen in [('N3', 200, X.n3_packet), ('N773', 99, n773)]:
        g = rng(typ)
        packets = [gen(g) for _ in range(n)]
        for pack in packets:
            if typ == 'N773':
                for m, r in zip(pack, E):
                    m[0] = r[0]
            validate(pack, False)
        arrays[typ] = score(grid(packets), audit=5)
        print(typ, n, arrays[typ][:, :, 1].mean(0), flush=True)
    S = N.Structure(E, maxlag=0)
    for typ, n, sweeps in [('N1', 999, 20)]:
        g = np.random.default_rng(rng(typ).getrandbits(128))
        V, valid = N.n1_draws(S, n, sweeps, g)
        assert len(V) == n and not N.violations(S, V).any()
        packets = [N.rows_from(S, v) for v in V]
        for pack in packets:
            validate(pack, True)
        res[typ] = dict(valid=valid, sweeps=sweeps, slots=S.ns, perm=len(S.perm), must=S.nmust,
                        changed=float(np.mean(V[:, S.perm] != S.val[S.perm])))
        arrays[typ] = score(grid(packets), audit=8)
        print(typ, res[typ], flush=True)
    np.savez_compressed(TMP / 'nulls.npz', **arrays)
    output('null_checks', dict(info=res, seconds=time.perf_counter()-t0))


def header():
    res = {}
    for typ in ['labels', 'decks']:
        g = rng(typ)
        samples = []
        masks = []
        for i in range(8):
            pack = X.relabelled(g, E) if typ == 'labels' else E
            decks = DK if typ == 'labels' else {k: X.random_deck(g, b) for k, b in DK.items()}
            validate(pack, False)
            capture = {}
            rows = score(grid([pack]), decks, audit=1, capture=capture)
            samples.append(rows[0])
            masks.append(capture)
        res[typ] = np.array(samples)
        for key in ['RF'] + [name for name in READ if name.endswith('U0')]:
            m = [z[key] for s, z in zip(samples, masks) if s[READ.index(key), 0] >= 0]
            assert all(np.array_equal(x, m[0]) for x in m)
    return res


if __name__ == '__main__':
    base()
