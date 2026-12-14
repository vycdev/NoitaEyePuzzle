import json, numpy as np
from decks import deck_from, SEED
from w678_links import load, events, maps_from, GAPS, POWERS
msgs = load('messages.json')
dr, _ = deck_from(SEED, 'round'); dt, _ = deck_from(SEED, 'trunc')
real = maps_from(dr, dt)
names = [f'{d}^{e}' for d in ('Dr', 'Dt') for e in POWERS]
ev = events(msgs, 1, list(range(9)))
rows = []
for name, M in zip(names, real):
    for m in GAPS:
        A, B = ev[m]
        x = (M[B] - A) % 83
        cnt = np.sort(np.bincount(x, minlength=83))[::-1]
        cum = np.cumsum(cnt) / cnt.sum()
        need95 = int(np.searchsorted(cum, 0.95) + 1)
        rows.append({'map': name, 'lag': m, 'events': int(len(x)), 'distinct': int((cnt > 0).sum()),
                     'values_for_95pct': need95, 'top30_share': float(cum[29]), 'zero_count': int((x == 0).sum())})
json.dump(rows, open('autokey.json', 'w'), indent=1)
print('min values_for_95pct', min(r['values_for_95pct'] for r in rows), 'max top30 share', max(r['top30_share'] for r in rows),
      'min distinct', min(r['distinct'] for r in rows))
