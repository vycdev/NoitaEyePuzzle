"""W761 controls (synthetic only): tiny exhaustive, planted positives, negatives, order sensitivity, timing."""
import itertools
import json
import random
import sys
import time
from collections import Counter
from pathlib import Path

import numpy as np

import w761lib as V

OUT = V.TR.ROOT / 'results/work/W761'
OUT.mkdir(parents=True, exist_ok=True)
U = V.U
M = V.M


def tiny(rng, stats):
    for trial in range(400):
        m = rng.choice((5, 6, 7, 8))
        T = rng.randrange(2, 5)
        perms = [rng.sample(range(m), m) for _ in range(T)]
        inv = [[0] * m for _ in range(T)]
        for t in range(T):
            for c, v in enumerate(perms[t]):
                inv[t][v] = c
        k = [rng.randrange(m) for _ in range(T)]
        nf = rng.randrange(2, 6)
        fam = {}
        for g in range(nf):
            evs = {(rng.randrange(T), rng.randrange(m)) for _ in range(rng.randrange(1, 4))}
            fam[g] = sorted(evs)
        # route 1 inverse, route 2 forward
        m1 = {g: [_or(inv[t][(y - k[t] - h) % m] for t, y in evs) for h in range(m)] for g, evs in fam.items()}
        m2 = {g: [_or(next(c for c in range(m) if (perms[t][c] + h + k[t]) % m == y) for t, y in evs)
                  for h in range(m)] for g, evs in fam.items()}
        assert m1 == m2
        best = U.brute_min_union([m1[g] for g in fam], m=m)
        evl = [(g, t, y) for g, evs in fam.items() for t, y in evs]
        for A in range(1, m + 1):
            order = sorted(m1, key=lambda g: (-min(U.popcount(v) for v in m1[g]), g))
            r0 = U.search_B([m1[g] for g in order], A, m=m).verdict
            r1 = V.bfs(m1, A)[0]
            r2, _, wit = V.decide_cpp(perms, k, evl, A, m=m)
            r3, _, wit3 = V.decide2(m2, A)
            exp = 'FEASIBLE' if best <= A else 'REJECT'
            assert r0 == exp and r1 == exp and r2 == exp and r3 == exp, (trial, A, best, r0, r1, r2, r3)
            for w in (wit, wit3):
                if w is not None:
                    assert U.popcount(V.witness_union(m2, w)) <= A
            stats['tiny_' + exp] += 1
    return stats


def _or(xs):
    v = 0
    for x in xs:
        v |= 1 << x
    return v


def plant_text(rng, book, start, wires_len):
    text = []
    for n in wires_len:
        ln = n - start
        pos = rng.randrange(len(book) - ln)
        text.append(list(book[pos:pos + ln]))
    for src, parts, n in V.W.OPEN:
        mlen = n - (start - 1)
        for q in parts:
            text[q][:mlen] = text[src][:mlen]
    for p, q, a, n in V.TR.RUNS:
        text[q][a - start:a + n - start] = text[p][a - start:a + n - start]
    return text


def make_plant(rng, conf, lang, word, order='W761', consecutive=False, text=None):
    start = conf[1]
    n = max(V.TR.LENGTHS) - start
    B, fp, F, Fi, J = V.TR.material(conf, n)
    alpha = V.ALPHA[lang]
    A = len(alpha)
    if text is None:
        text = plant_text(rng, V.TR.book(lang), start, V.TR.LENGTHS)
    S = list(range(A)) if consecutive else rng.sample(range(M), A)
    if not consecutive:
        rng.shuffle(S)
    X = dict(zip(alpha, S))
    H = {g: rng.randrange(M) for g in range(83)}
    k = V.kstream(word, n)
    wires = []
    for p, s in enumerate(text):
        w = [V.L.C0[p], 66, 5][:start]
        w += V.encode_panel(B, fp, J, k, H, [X[x] for x in s], order=order)
        wires.append(w)
    return dict(wires=wires, H=H, X=X, S=set(S), k=k, A=A, text=text)


def check_cell(conf, wires, k, A, want, stats, tag, timing):
    mat, ev = V.events(conf, wires)
    assert ev == [[(g, t, y) for g, t, y in seq] for seq in V.events_physical(mat, wires)]
    fam = V.families(ev)
    m1 = V.masks_inverse(fam, mat['Fi'], k)
    m2 = V.masks_forward(fam, mat['J'], k)
    assert m1 == m2
    t0 = time.process_time()
    r1, e1, depth, sizes, used = V.bfs(m1, A)
    t1 = time.process_time()
    w0 = time.perf_counter()
    evl = [e for seq in V.events_physical(mat, wires) for e in seq]
    r2, n2, wit = V.decide_cpp(mat['J'], k, evl, A)
    t2 = time.process_time() + (time.perf_counter() - w0)
    timing.append((tag, A, r1, r2, e1, n2, round(t1 - t0, 3), round(t2 - t1, 3), depth))
    if 'UNKNOWN' not in (r1, r2):
        assert r1 == r2, (tag, r1, r2)
    if wit is not None:
        H = dict(wit)
        for g in range(83):
            H.setdefault(g, 0)
        S = V.replay_witness(mat, wires, k, H, ev)
        assert len(S) <= A
    stats[f'{tag}_{r1}_{r2}'] += 1
    if want is not None and want not in (r1, r2):
        stats[f'{tag}_UNEXPECTED'] += 1
    return r1, r2


def w746_local_fail(conf, wires, A):
    """W746 local test for a consecutive palette 0..A-1: each (g,t) group's z must fit one translate."""
    mat, ev = V.events(conf, wires)
    Fi = mat['Fi']
    groups = {}
    for seq in ev:
        for g, t, y in seq:
            groups.setdefault((g, t), set()).add(int(Fi[t][y]))
    bad = 0
    for zs in groups.values():
        if not any(all((z - d) % M < A for z in zs) for d in range(M)):
            bad += 1
    return bad, len(groups)


def main():
    rng = random.Random(761)
    stats = Counter()
    t0 = time.process_time()
    tiny(rng, stats)
    stats['tiny_seconds'] = round(time.process_time() - t0, 2)
    print('tiny', dict(stats), flush=True)
    timing = []
    order_rows = []
    ks = [None] + list(V.WORDS)
    i = 0
    for conf in V.TR.configs():
        for lang in ('EN27', 'FI30'):
            word = ks[i % len(ks)]
            i += 1
            n = max(V.TR.LENGTHS) - conf[1]
            pl = make_plant(rng, conf, lang, word)
            k = pl['k']
            A = pl['A']
            tag = V.TR.label(conf) + '/' + lang
            # positives at true A and at 37
            check_cell(conf, pl['wires'], k, A, 'FEASIBLE', stats, 'pos', timing)
            check_cell(conf, pl['wires'], k, 37, 'FEASIBLE', stats, 'pos37', timing)
            # negatives: wrong orientation, wrong k, W746 order
            other = (conf[0], conf[1], 1 - conf[2])
            check_cell(other, pl['wires'], k, 37, 'REJECT', stats, 'neg_orient', timing)
            wrongk = V.kstream(ks[(ks.index(word) + 3) % len(ks)], n)
            check_cell(conf, pl['wires'], wrongk, 37, 'REJECT', stats, 'neg_k', timing)
            p746 = make_plant(rng, conf, lang, word, order='W746', text=pl['text'])
            check_cell(conf, p746['wires'], p746['k'], 37, 'REJECT', stats, 'neg_w746order', timing)
            # order sensitivity: consecutive-palette W761 plant under W746's local test
            pc = make_plant(rng, conf, lang, word, consecutive=True, text=pl['text'])
            bad, ng = w746_local_fail(conf, pc['wires'], A)
            pc746 = make_plant(rng, conf, lang, word, order='W746', consecutive=True, text=pl['text'])
            bad746, ng746 = w746_local_fail(conf, pc746['wires'], A)
            assert bad746 == 0  # own-order plant must pass W746's local test (sanity)
            order_rows.append((tag, word, bad, ng))
            print(tag, word, 'done', round(time.process_time() - t0, 1), flush=True)
    stats['seconds'] = round(time.process_time() - t0, 2)
    res = dict(stats=dict(stats), timing=timing, w761_consecutive_under_w746_local=order_rows)
    (OUT / 'controls.json').write_text(json.dumps(res, separators=(',', ':')) + '\n')
    print(json.dumps(dict(stats), indent=1))
    tt = [r for r in timing]
    for tag in ('pos', 'pos37', 'neg_orient', 'neg_k', 'neg_w746order'):
        rows = [r for r in tt if r[0] == tag]
        print(tag, 'max t1 %.2f max t2 %.2f max ext %d max nodes %d' % (
            max(r[6] for r in rows), max(r[7] for r in rows), max(r[4] for r in rows), max(r[5] for r in rows)))


if __name__ == '__main__':
    main()
