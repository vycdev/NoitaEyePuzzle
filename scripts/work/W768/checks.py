"""W768 controls (run before the eye arc statistic): reader replay, enumerator agreement, planted packets."""
import json
import random
import sys
import time

import numpy as np

import w768lib as L

t0 = time.time()
msgs = L.load_eyes()
dks = L.decks()
cells = L.reader_cells()
CMAX = max(len(m) for m in msgs)
rep = {'reader_replay': {}, 'plants': [], 'enum_tiny': None}

# 1. reader replay: own code vs w721lib / explicit lookup, on the eyes' glyph sequences (ranks only, no arcs)
#    and on 20 head-permuted decks per base deck.
rng = random.Random(768900)
for cell in cells + [L.RAW]:
    ok = 0
    for trial in range(21):
        d2 = dict(dks)
        if trial:
            d2 = {k: L.head_permuted(v, rng) for k, v in dks.items()}
        a = L.ranks(cell, msgs, d2)
        b = L.ranks_ref(cell, msgs, d2)
        assert a[0] == b[0] and [x is None for x in a[1]] == [x is None for x in b[1]], cell
        ok += 1
    rep['reader_replay']['/'.join(cell)] = ok
print('reader replay ok', time.time() - t0, flush=True)

# 2. tiny exhaustive check of the arc method against translate enumeration on random small packets
rng = random.Random(768901)
nt = 0
for m in (82, 83, 41):
    for _ in range(300):
        npnl = rng.randint(1, 9)
        C = rng.randint(1, 12)
        Y = -np.ones((npnl, C), dtype=np.int64)
        for p in range(npnl):
            for c in range(C):
                if rng.random() < 0.85:
                    Y[p, c] = rng.randrange(m)
        # bias some packets toward narrow arcs
        if rng.random() < 0.5:
            base = rng.randrange(m)
            w = rng.randint(1, 40)
            Y = np.where(Y >= 0, (base + Y % w) % m, -1)
        top = np.zeros(C, dtype=np.int64)
        us = L.UNITS[m]
        cov = L.cover_lengths(Y, m, us)
        for A in (15, 27, 30, 37) if m != 41 else (15, 13, 18):
            for ui, u in enumerate(us):
                fast = [c for c in range(C) if cov[ui, c] > A]
                slow = L.enum_E(Y, top, m, u, set(range(A)))
                assert fast == slow, (m, A, u)
                # sign symmetry
                slow2 = L.enum_E(Y, top, m, (m - u) % m, set(range(A)))
                assert slow2 == slow
                nt += 1
rep['enum_tiny'] = nt
print('arc vs enumeration ok', nt, time.time() - t0, flush=True)

# 3. planted packets: 50 per reader family (25 EN27 A=27, 25 FI30 A=30; maps alternate j/spread)
rng = random.Random(768004)
heads = [m[0] for m in msgs]
lengths = [len(m) for m in msgs]
fam = [('SD', 'D', 'c1'), ('SD', 'D9', 'c3'), ('slot', 'D', 'c1'), ('slot', 'D9', 'c3'),
       ('M', 'D', 'F3U0'), ('M', 'D', 'F3U1'), ('M', 'D9', 'F2U0'), ('M', 'D9', 'F2U1'), L.RAW]
from math import gcd


def alias(c1, c2):
    return c1[0] == c2[0] and c1[1] == c2[1] and c1[0] in ('SD', 'slot', 'raw')


fails = []
for cell in fam:
    m = L.modulus(cell[0])
    for i in range(50):
        lang = 'EN' if i < 25 else 'FI'
        A = 27 if lang == 'EN' else 30
        mp = 'j' if i % 2 == 0 else 's'
        X = L.plant_texts(rng, lang, lengths)
        a = rng.choice([u for u in range(1, m) if gcd(u, m) == 1])
        key = [rng.randrange(m) for _ in range(CMAX)]
        pm = L.encode_plant(cell, dks, X, heads, a, key, A, mp)
        # own SD encoder must agree with w721lib's
        if cell[0] == 'SD':
            st = L.start_of('SD', cell[2])
            for p in range(9):
                ys = [(a * L.letter_value(X[p][c], A, mp, m) + key[c]) % m for c in range(st, len(X[p]))]
                head = [heads[p]] + ([66, 5] if st == 3 else [])
                assert L.own_enc_sd(dks[cell[1]], ys, st, head) == pm[p]
        # true reader
        ys, fl = L.ranks(cell, pm, dks)
        Y, top = L.clock_matrix(ys, fl, L.start_of(cell[0], cell[2]), CMAX, [len(x) for x in pm])
        ainv = pow(a, -1, m)
        pal = L.palette(mp, A, m)
        e_enum = L.enum_E(Y, top, m, ainv, pal)
        ev = L.evaluate(Y, top, cell[0])
        if mp == 's' and m == 82 and A == 30:
            lab = 'S30'
        else:
            lab = 'P%d' % A
        ok_true = (len(e_enum) == 0 and ev[lab]['minE'] == 0)
        # wrong readers
        wrong = {}
        for c2 in cells + [L.RAW]:
            if c2 == cell or alias(c2, cell):
                continue
            y2, f2 = L.ranks(c2, pm, dks)
            Y2, t2 = L.clock_matrix(y2, f2, L.start_of(c2[0], c2[2]), CMAX, [len(x) for x in pm])
            ev2 = L.evaluate(Y2, t2, c2[0])
            wrong['/'.join(c2)] = min(ev2[k]['minE'] for k in ev2 if k in ('P%d' % A, 'S30'))
        def near(c2s):
            k2, d2, f2_ = c2s.split('/')
            if k2 == 'M' and cell[0] == 'M' and d2 == cell[1] and f2_[2:] == cell[2][2:]:
                return 'M-frame'
            if {k2, cell[0]} == {'SD', 'slot'} and d2 == cell[1]:
                return 'SD-slot'
            return None
        strict = {k: v for k, v in wrong.items() if near(k) is None}
        nearw = {k: v for k, v in wrong.items() if near(k) is not None}
        ok_wrong = min(strict.values()) > 2
        doubles = sum(1 for p in pm for x, y in zip(p[1:], p[2:]) if x == y)
        rec = {'cell': '/'.join(cell), 'lang': lang, 'A': A, 'map': mp, 'a': a, 'true_enumE': len(e_enum),
               'true_minE': ev[lab]['minE'], 'wrong_min': min(strict.values()),
               'wrong_argmin': min(strict, key=strict.get),
               'near_alias': {k: v for k, v in nearw.items() if v <= 2}, 'doubles': doubles, 'ok': ok_true and ok_wrong}
        rep['plants'].append(rec)
        if not rec['ok']:
            fails.append(rec)
    print(cell, 'plants done', time.time() - t0, flush=True)

rep['plant_failures'] = fails
rep['seconds'] = time.time() - t0
json.dump(rep, open(L.OUT / 'checks.json', 'w'), indent=1)
print('PLANTS', len(rep['plants']), 'failures', len(fails))
for f in fails[:10]:
    print(f)
