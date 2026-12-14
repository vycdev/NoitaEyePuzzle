"""W768 eye run: arc test for every reader cell, unit and palette; independent translate enumeration of every E."""
import json
import time

import numpy as np

import w768lib as L

t0 = time.time()
msgs = L.load_eyes()
dks = L.decks()
CMAX = max(len(m) for m in msgs)
lengths = [len(m) for m in msgs]
out = {'cells': {}, 'enum_checked': 0, 'literal_82_in_83': {}}
for cell in L.reader_cells() + [L.RAW]:
    kind = cell[0]
    ys, fl = L.ranks(cell, msgs, dks)
    st = L.start_of(kind, cell[2])
    Y, dead = L.clock_matrix(ys, fl, st, CMAX, lengths)
    ev = L.evaluate(Y, dead, kind, detail=True)
    rec = {'fails': fl, 'tests': {}}
    for lab, m, A, red in L.tests_for(kind):
        r = ev[lab]
        us = L.UNITS[m]
        Ym = np.where(Y >= 0, Y % m, -1) if red else Y
        # independent enumeration for every unit
        for ui, u in enumerate(us):
            slow = L.enum_E(Ym, dead, m, u, set(range(A)))
            fast = [int(c) for c in np.flatnonzero(r['bad'][ui])]
            assert slow == fast, (cell, lab, u)
            out['enum_checked'] += 1
        ui = int(np.argmin(r['E']))
        rec['tests'][lab] = {'minE': r['minE'], 'unit': r['u'], 'E_sorted': sorted(int(x) for x in r['E'])[:5],
                             'prefix': r['prefix'], 'wstar': r['wstar'], 'nclocks': r['nclocks'],
                             'best_bad_clocks_first10': [int(c) for c in np.flatnonzero(r['bad'][ui])][:10]}
    nd = [len({int(v) for v in Y[:, c] if v >= 0}) for c in range(CMAX)]
    rec['distinct_per_clock_mean_c25_98'] = float(np.mean(nd[25:99]))
    out['cells']['/'.join(cell)] = rec
    # side check: literal floor(82j/A) palettes inside Z/83 (slot, raw), all 82 units
    if L.modulus(kind) == 83:
        side = {}
        for A in L.AS:
            pal = {(82 * j) // A for j in range(A)}
            best = None
            for u in range(1, 83):
                e = len(L.enum_E(Y, dead, 83, u, pal))
                if best is None or e < best[0]:
                    best = (e, u)
            side[A] = best
        out['literal_82_in_83']['/'.join(cell)] = side
    print(cell, {k: (v['minE'], v['prefix'], v['wstar']) for k, v in rec['tests'].items()}, round(time.time() - t0, 1),
          flush=True)

menu = [(c, lab) for c, rec in out['cells'].items() if not c.startswith('raw') for lab in rec['tests']]
best = min(menu, key=lambda x: out['cells'][x[0]]['tests'][x[1]]['minE'])
out['menu_min'] = {'cell': best[0], 'test': best[1], 'minE': out['cells'][best[0]]['tests'][best[1]]['minE']}
for A in ('P27', 'P30', 'P37', 'S30'):
    vals = [(rec['tests'][A]['minE'], c) for c, rec in out['cells'].items() if A in rec['tests'] and not c.startswith('raw')]
    out['menu_min_' + A] = min(vals)
out['max_prefix'] = max((rec['tests'][lab]['prefix'], c, lab) for c, rec in out['cells'].items()
                        if not c.startswith('raw') for lab in rec['tests'])
out['seconds'] = time.time() - t0
json.dump(out, open(L.OUT / 'eye.json', 'w'), indent=1)
print('MENU MIN', out['menu_min'], 'per test', {A: out['menu_min_' + A] for A in ('P27', 'P30', 'P37', 'S30')})
print('max prefix', out['max_prefix'], 'enum checked', out['enum_checked'])
print('literal 82 in 83', out['literal_82_in_83'])
