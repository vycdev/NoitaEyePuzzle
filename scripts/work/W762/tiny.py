"""Control (a): tiny exhaustive packets. Brute force straight from the family definition (W738's grouping
enumerator, all selectors, both tables, every word) versus the W762 search, with certificates replayed."""
import itertools
import json
import os
import sys
from random import Random

import numpy as np

import w762lib as W
import checkcert

sys.path.insert(0, str(W.REPO / 'scripts' / 'work' / 'W738'))
import w738lib  # noqa: E402  (only its brute-force grouping enumerator is used)

GROUPS = {}


def groupings(n):
    if n not in GROUPS:
        GROUPS[n] = list(w738lib.groupings(n, 3))
    return GROUPS[n]


def brute(ev, d, n, per=None, word=None):
    nl = (n - 1) // 3 + 1
    combos = np.array([pp + hh for pp in itertools.product((0, 1), repeat=nl)
                       for hh in itertools.product(range(3), repeat=2 * nl)], dtype=np.int64)
    Pc, Hc = combos[:, :nl], combos[:, nl:]
    t = np.array([e[0] for e in ev]); a = np.array([e[1] for e in ev])
    s = np.array([e[2] for e in ev]); o = np.array([e[3] for e in ev])
    dd = np.array([d[x] for x in t])
    mm = per if per is not None else len(word)
    res = t % mm
    for Lr, Tr in groupings(n):
        Lr = np.array(Lr); Tr = np.array(Tr)
        sel = Pc[:, Lr[s]]                       # (combos, ev)
        idx = sel * nl + Lr[o][None, :]
        Hv = np.take_along_axis(Hc, idx, axis=1)
        V = (Tr[a][None, :] - Hv - dd[None, :]) % 3   # must equal w[t % m]
        if word is not None:
            ok = np.all(V == np.array(word)[res][None, :], axis=1)
        else:
            ok = np.ones(len(combos), bool)
            for r in range(mm):
                cols = np.nonzero(res == r)[0]
                if len(cols) > 1:
                    ok &= np.all(V[:, cols] == V[:, cols[:1]], axis=1)
        if ok.any():
            return True
    return False


def plant(rng, n, lens, j, d, per):
    nl = (n - 1) // 3 + 1
    Lr, Tr = rng.choice(groupings(n))
    P = [rng.randrange(2) for _ in range(nl)]
    H = [rng.randrange(3) for _ in range(2 * nl)]
    w = [rng.randrange(3) for _ in range(per)]
    spell = {}
    for r in range(n):
        spell.setdefault((Lr[r], Tr[r]), []).append(r)
    y = []
    for ln in lens:
        z = []
        for t in range(ln):
            x = rng.randrange(nl)
            tag = (d[t] + w[t % per] + (H[P[Lr[z[t - j]]] * nl + Lr[z[t - 3 + j]]] if t >= 2 else 0)) % 3
            opts = spell.get((x, tag))
            if not opts:
                opts = [r for r in range(n) if Tr[r] == tag]
            z.append(rng.choice(opts))
        y.append(z)
    return y, w


def main():
    rng = Random(762)
    out = []
    agree = dict(total=0, excluded_ok=0, sat_ok=0, unknown=0, mismatch=0, cert_ok=0, cert_lines=0)
    os.makedirs('certs', exist_ok=True)
    for it in range(int(sys.argv[1]) if len(sys.argv) > 1 else 120):
        n = (4, 7)[it % 2]
        j = 1 + (it // 2) % 2
        per = 1 + (it // 4) % 3
        lens = [rng.randrange(3, 7 if n == 7 else 9) for _ in range(rng.randrange(2, 4))]
        d = [rng.randrange(3) for _ in range(max(lens))]
        planted = it % 3 == 0
        if planted:
            y, w = plant(rng, n, lens, j, d, per)
        else:
            y = [[rng.randrange(n) for _ in range(ln)] for ln in lens]
            w = [rng.randrange(3) for _ in range(per)]
        ev = W.events(y, j)
        if not ev:
            continue
        for lit in (False, True):
            if lit:
                truth = brute(ev, d, n, word=w)
                r = W.solve(ev, d, n=n, word=w, leafdim=12, cert='certs/tiny.txt')
                mode, mm = 0, len(w)
            else:
                truth = brute(ev, d, n, per=per)
                r = W.solve(ev, d, n=n, period=per, leafdim=12, cert='certs/tiny.txt')
                mode, mm = 1, per
            agree['total'] += 1
            st = r['status']
            if st == 'EXCLUDED':
                ok = not truth
                agree['excluded_ok' if ok else 'mismatch'] += 1
                order = W.order_of(ev, n)
                c = checkcert.check('certs/tiny.txt', ev, d, order, mode, mm, word=w if lit else None)
                assert c['kraft_complete'], c
                agree['cert_ok'] += c['kraft_complete']
                agree['cert_lines'] += c['closed']
            elif st == 'SAT':
                ok = truth
                agree['sat_ok' if ok else 'mismatch'] += 1
            else:
                agree['unknown'] += 1
                ok = True
            out.append(dict(it=it, n=n, j=j, per=per, lit=lit, planted=planted, truth=truth, status=st,
                            nodes=r['nodes']))
            if not ok:
                print('MISMATCH', out[-1], r, flush=True)
    print(json.dumps(agree))
    json.dump(dict(summary=agree, runs=out), open('tiny_out.json', 'w'))


if __name__ == '__main__':
    main()
