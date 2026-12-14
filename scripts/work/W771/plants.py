"""W771 plants: (a) homophonic, (b) clock-synchronous G(c) (W772's G arm, SD on D), (c) W758F T1 tape on D.
Usage:
  python -I plants.py pilot LANG            # calibration of c for (b): 40 packets per c, analytic N1 mean
  python -I plants.py main ARM LANG [c] [n] # ARM in a,b,c; n packets (default 200); c = class count for arm b
"""
import json
import random
import sys
import time
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
for cand in (HERE.parent / 'W758F', HERE / 'ref'):
    if (cand / 'w758flib.py').exists():
        sys.path.insert(0, str(cand))
        break
import w758flib as W
import w771lib as L

COPY_RUNS = [(1, 0, [(29, 32), (37, 49)]), (8, 6, [(25, 27), (29, 31), (38, 40)])]
CS = [2, 3, 4, 6, 8, 12, 16, 24, 41, 83]
ALEN = {'EN': 27, 'FI': 30}


class Redraw(Exception):
    pass


def eye_tree(eye):
    n = len(eye)
    F = [[None] * n for _ in range(n)]
    for i in range(n):
        for j in range(n):
            if i != j:
                F[i][j] = next(c for c in range(1, min(len(eye[i]), len(eye[j]))) if eye[i][c] != eye[j][c])
    par = [None] * n
    for j in range(1, n):
        par[j] = max(range(j), key=lambda i: (F[i][j], -i))
    return F, par


def plant_letters(rng, lang, eye, F, par):
    """W765's rule with start = 3 (frame c3) on w758flib's book."""
    text, al = W.book(lang)
    panels = []
    for j in range(9):
        Lj = len(eye[j])
        tries = 0
        while True:
            tries += 1
            s0 = rng.randrange(0, len(text) - Lj)
            own = {c: text[s0 + c] for c in range(3, Lj)}
            if par[j] is None:
                break
            fp = F[par[j]][j]
            for c in range(3, fp):
                own[c] = panels[par[j]][c]
            others = {panels[i][fp] for i in range(j) if F[i][j] == fp}
            if own[fp] not in others:
                break
            assert tries < 1000
        panels.append(own)
    for cp, src, ranges in COPY_RUNS:
        for a, b in ranges:
            for c in range(a, b + 1):
                panels[cp][c] = panels[src][c]
    return panels


def copy_src(j, c, F, par):
    """Source panel whose glyph panel j copies at clock c (shared opening or copy run), else None."""
    if par[j] is not None and c < F[par[j]][j]:
        return par[j]
    for cp, src, ranges in COPY_RUNS:
        if cp == j and any(a <= c <= b for a, b in ranges):
            return src
    return None


def enc_a(rng, lang, eye, F, par, letters):
    A = ALEN[lang]
    sizes = W.natural_sizes(lang, A)
    g = list(range(83))
    rng.shuffle(g)
    G, k = [], 0
    for z in sizes:
        G.append(g[k:k + z])
        k += z
    rows = []
    for j in range(9):
        row = list(eye[j][:3])
        for c in range(3, len(eye[j])):
            src = copy_src(j, c, F, par)
            if src is not None:
                v = rows[src][c]
            else:
                ch = [x for x in G[letters[j][c]] if x != row[-1]]
                if not ch:
                    raise Redraw
                v = rng.choice(ch)
            if v == row[-1]:
                raise Redraw
            row.append(v)
        rows.append(row)
    return rows


def enc_b(rng, lang, eye, letters, ncls, D, pos):
    A = ALEN[lang]
    g = list(range(83))
    rng.shuffle(g)
    cls = [0] * 83
    for r, x in enumerate(g):
        cls[x] = r % ncls
    tab = {}
    rows = []
    for j in range(9):
        row = list(eye[j][:3])
        for c in range(3, len(eye[j])):
            prev = row[-1]
            key = (c, cls[prev])
            if key not in tab:
                tab[key] = rng.sample(range(82), A)
            y = tab[key][letters[j][c]]
            row.append(D[y] if y < pos[prev] else D[y + 1])
        rows.append(row)
    return rows


def enc_c(rng, lang, eye, letters, D):
    A = ALEN[lang]
    ctx = W.make_ctx(rng, lang, A, 'natural')
    ctx.B = list(D)
    ctx.PL = [[c for c in D if ctx.pid[c] == i] for i in range(A)]
    st0 = [5, rng.randrange(1, W.P)]
    rows = []
    for j in range(9):
        st = list(st0)
        try:
            body = [W.step('T1', ctx, st, letters[j][c]) for c in range(3, len(eye[j]))]
        except W.Impossible:
            raise Redraw
        rows.append(list(eye[j][:3]) + body)
    return rows


def make_packet(rng, arm, lang, eye, F, par, D, pos, ncls=None):
    while True:
        letters = plant_letters(rng, lang, eye, F, par)
        try:
            if arm == 'a':
                rows = enc_a(rng, lang, eye, F, par, letters)
            elif arm == 'b':
                rows = enc_b(rng, lang, eye, letters, ncls, D, pos)
            else:
                rows = enc_c(rng, lang, eye, letters, D)
        except Redraw:
            continue
        if any(r[i] == r[i + 1] for r in rows for i in range(len(r) - 1)):
            continue
        assert [len(r) for r in rows] == [len(r) for r in eye]
        return rows


def decide(e, n1sum, k):
    """Fixed rule with normal-approximation thresholds from the plant's own N1 draws."""
    m = {x: n1sum[x].mean() for x in ('E0', 'S3', 'S3E0')}
    s = {x: n1sum[x].std(ddof=1) for x in ('E0', 'S3', 'S3E0')}
    clock = e['E0'] > m['E0'] + 3.0902 * s['E0'] and e['rank0'] == 1 and \
        m['S3'] - 1.96 * s['S3'] <= e['S3'] <= m['S3'] + 1.96 * s['S3']
    cursor = e['S3E0'] > m['S3E0'] + 3.0902 * s['S3E0'] and e['rank0'] > 1
    nothing = e['rank0'] > 1 and e['Z0'] < 2
    return 'CLOCK-TIED' if clock else 'CURSOR-LIKE' if cursor else 'NOTHING' if nothing else 'UNCLEAR'


def main():
    mode = sys.argv[1]
    eye = L.load_eyes()
    atl, _ = L.atlas_set()
    F, par = eye_tree(eye)
    D = L.deck()
    pos = [0] * 83
    for i, v in enumerate(D):
        pos[v] = i
    t0 = time.time()
    if mode == 'pilot':
        lang = sys.argv[2]
        npk = int(sys.argv[3]) if len(sys.argv) > 3 else 40
        rng = random.Random(f'7713/pilot/{lang}')
        out = {}
        for ncls in CS:
            ex = []
            for _ in range(npk):
                rows = make_packet(rng, 'b', lang, eye, F, par, D, pos, ncls)
                S = L.Structure(rows, atlas=atl)
                idx = S.index_arrays('prim')
                E, ev, nc = L.rates(L.with_dummy(S.val, 1), idx)
                am = L.analytic_mean(S, idx)
                ex.append(float(E[0, 0] - am[0] / nc[0]))
            out[ncls] = dict(mean_excess=float(np.mean(ex)), sd=float(np.std(ex, ddof=1)))
            print(lang, ncls, out[ncls], round(time.time() - t0, 1), flush=True)
        json.dump(out, open(L.OUT / f'pilot_{lang}.json', 'w'), indent=1)
        return
    arm, lang = sys.argv[2], sys.argv[3]
    ncls = int(sys.argv[4]) if len(sys.argv) > 4 and arm == 'b' else None
    npk = int(sys.argv[5]) if len(sys.argv) > 5 else 200
    rng = random.Random(f'7713/{arm}/{lang}/{ncls}')
    nrng = np.random.default_rng(abs(hash((7714, arm, lang))) % (2 ** 32))
    res = []
    for k in range(npk):
        rows = make_packet(rng, arm, lang, eye, F, par, D, pos, ncls)
        S = L.Structure(rows, atlas=atl)
        idx = S.index_arrays('prim')
        E, ev, nc = L.rates(L.with_dummy(S.val, 1), idx)
        e = {x: float(v[0]) for x, v in L.summarize(E).items()}
        V = L.with_dummy(S.val, 200)
        L.swap_sweeps(S, V, 20, nrng)
        V = V[L.violations(S, V) == 0]
        En = L.rates(V, idx)[0]
        n1 = L.summarize(En)
        am = L.analytic_mean(S, idx) / nc
        res.append(dict(E=E[0].tolist(), n1_mean=En.mean(0).tolist(), analytic=am.tolist(), kept=len(V),
                        verdict=decide(e, n1, k), E0=e['E0'], Z0=e['Z0'], rank0=e['rank0'], S3=e['S3'],
                        n1_E0_mean=float(n1['E0'].mean()), n1_E0_sd=float(n1['E0'].std(ddof=1)),
                        n1_S3_mean=float(n1['S3'].mean()), n1_S3_sd=float(n1['S3'].std(ddof=1))))
        if k % 20 == 0:
            print(arm, lang, k, res[-1]['verdict'], round(res[-1]['E0'] - res[-1]['n1_E0_mean'], 4), len(V),
                  round(time.time() - t0, 1), flush=True)
    from collections import Counter
    summ = dict(arm=arm, lang=lang, ncls=ncls, n=npk, verdicts=dict(Counter(r['verdict'] for r in res)),
                clock_share=sum(r['verdict'] == 'CLOCK-TIED' for r in res) / npk,
                mean_excess_E0=float(np.mean([r['E0'] - r['n1_E0_mean'] for r in res])),
                mean_profile_excess=np.mean([np.array(r['E']) - np.array(r['n1_mean']) for r in res], 0).tolist(),
                kept_min=min(r['kept'] for r in res), seconds=round(time.time() - t0, 1))
    json.dump(dict(summary=summ, plants=res), open(L.OUT / f'plants_{arm}_{lang}.json', 'w'))
    print(json.dumps({k: v for k, v in summ.items() if k != 'mean_profile_excess'}))


if __name__ == '__main__':
    main()
