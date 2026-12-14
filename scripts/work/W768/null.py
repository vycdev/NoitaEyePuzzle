"""W768 nulls. Usage: python null.py D|D9|relabel [n]
D / D9: n head-permuted decks (D[0:74] permuted, D[74:] fixed), eyes unchanged, readers on that deck recomputed.
relabel: n packets with one uniform bijection of glyph values applied from c1 on (c0 kept), real D and D9.
Per packet, cell and test: min E over units, longest fitted prefix, W*. First 200 packets (all relabelled):
the min-E unit and two random units per test are recomputed by translate enumeration."""
import json
import random
import sys
import time

import numpy as np

import w768lib as L

which = sys.argv[1]
n = int(sys.argv[2]) if len(sys.argv) > 2 else (99 if which == 'relabel' else 9999)
seed = {'D': 768001, 'D9': 768002, 'relabel': 768003}[which]
rng = random.Random(seed)
erng = random.Random(seed + 100)
t0 = time.time()
eyes = L.load_eyes()
dks0 = L.decks()
CMAX = max(len(m) for m in eyes)
lengths = [len(m) for m in eyes]
if which == 'relabel':
    cells = L.reader_cells() + [L.RAW]
else:
    cells = [c for c in L.reader_cells() if c[1] == which]
labs = ['P27', 'P30', 'P37', 'S30']
minE = np.full((n, len(cells), 4), -1, dtype=np.int16)
pref = np.full((n, len(cells), 4), -1, dtype=np.int16)
wst = np.full((n, len(cells), 4), -1, dtype=np.int16)
nenum = 0
fit0 = 0
fit2 = 0
for i in range(n):
    if which == 'relabel':
        msgs = L.relabelled(eyes, rng)
        dks = dks0
    else:
        msgs = eyes
        dks = dict(dks0)
        dks[which] = L.head_permuted(dks0[which], rng)
    for ci, cell in enumerate(cells):
        kind = cell[0]
        ys, fl = L.ranks(cell, msgs, dks)
        Y, dead = L.clock_matrix(ys, fl, L.start_of(kind, cell[2]), CMAX, [len(m) for m in msgs])
        chk = i < 200
        ev = L.evaluate(Y, dead, kind, detail=chk)
        for lab, m, A, red in L.tests_for(kind):
            li = labs.index(lab)
            r = ev[lab]
            minE[i, ci, li] = r['minE']
            pref[i, ci, li] = r['prefix']
            wst[i, ci, li] = r['wstar']
            if chk:
                us = L.UNITS[m]
                Ym = np.where(Y >= 0, Y % m, -1) if red else Y
                pick = {int(np.argmin(r['E']))} | {erng.randrange(len(us)) for _ in range(2)}
                for ui in pick:
                    slow = L.enum_E(Ym, dead, m, us[ui], set(range(A)))
                    fast = [int(c) for c in np.flatnonzero(r['bad'][ui])]
                    assert slow == fast, (which, i, cell, lab)
                    nenum += 1
    if i % 1000 == 999:
        print(which, i + 1, round(time.time() - t0, 1), flush=True)

# summaries
summ = {'which': which, 'n': n, 'seed': seed, 'cells': ['/'.join(c) for c in cells], 'tests': labs,
        'enum_checked': nenum, 'seconds': time.time() - t0}
valid = minE >= 0
menuE = np.where(valid, minE, 10 ** 4).reshape(n, -1)
menu_cells = [ci for ci, c in enumerate(cells) if c[0] != 'raw']
mE = np.where(valid, minE, 10 ** 4)[:, menu_cells, :].reshape(n, -1).min(axis=1)
mP = np.where(valid, pref, -1)[:, menu_cells, :].reshape(n, -1).max(axis=1)
summ['menu_minE'] = {'min': int(mE.min()), 'q01': float(np.quantile(mE, .01)), 'q05': float(np.quantile(mE, .05)),
                     'median': float(np.median(mE)), 'max': int(mE.max()),
                     'n_fit0': int((mE == 0).sum()), 'n_fit_le2': int((mE <= 2).sum()),
                     'hist': {int(k): int(v) for k, v in zip(*np.unique(mE, return_counts=True))}}
summ['menu_maxprefix'] = {'max': int(mP.max()), 'q99': float(np.quantile(mP, .99)), 'median': float(np.median(mP)),
                          'hist': {int(k): int(v) for k, v in zip(*np.unique(mP, return_counts=True))}}
per = {}
for ci, c in enumerate(cells):
    for li, lab in enumerate(labs):
        v = minE[:, ci, li]
        if (v < 0).all():
            continue
        per['/'.join(c) + ':' + lab] = {
            'minE': [int(v.min()), float(np.quantile(v, .05)), float(np.median(v)), int(v.max())],
            'prefix_max': int(pref[:, ci, li].max()), 'prefix_q99': float(np.quantile(pref[:, ci, li], .99)),
            'wstar': [int(wst[:, ci, li].min()), float(np.median(wst[:, ci, li])), int(wst[:, ci, li].max())]}
summ['per_cell_test'] = per
json.dump(summ, open(L.OUT / ('null_%s.json' % which), 'w'), indent=1)
np.savez_compressed(L.OUT / ('null_%s_raw.npz' % which), minE=minE, pref=pref, wst=wst)
print('DONE', which, summ['menu_minE'], summ['menu_maxprefix']['max'], 'enum', nenum, round(time.time() - t0, 1))
