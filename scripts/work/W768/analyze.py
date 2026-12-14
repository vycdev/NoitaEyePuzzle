"""W768 summary: eyes against head-permuted-deck and relabelled nulls (menu-corrected and per cell/test)."""
import json
import numpy as np
import w768lib as L
eye = json.load(open(L.OUT / 'eye.json'))
labs = ['P27', 'P30', 'P37', 'S30']
out = {'per_cell': {}, 'menu': {}}
for which in ('D', 'D9', 'relabel'):
    s = json.load(open(L.OUT / ('null_%s.json' % which)))
    z = np.load(L.OUT / ('null_%s_raw.npz' % which))
    minE, pref, wst = z['minE'], z['pref'], z['wst']
    cells = s['cells']
    menu_idx = [i for i, c in enumerate(cells) if not c.startswith('raw')]
    eyeE = min(eye['cells'][cells[i]]['tests'][l]['minE'] for i in menu_idx for l in eye['cells'][cells[i]]['tests'])
    eyeP = max(eye['cells'][cells[i]]['tests'][l]['prefix'] for i in menu_idx for l in eye['cells'][cells[i]]['tests'])
    eyeW = {}
    v = np.where(minE >= 0, minE, 10 ** 4)[:, menu_idx, :].reshape(len(minE), -1).min(axis=1)
    p = np.where(pref >= 0, pref, -1)[:, menu_idx, :].reshape(len(minE), -1).max(axis=1)
    out['menu'][which] = {'n': int(len(v)), 'eye_menu_minE': eyeE, 'null_minE_median': float(np.median(v)),
                          'null_minE_range': [int(v.min()), int(v.max())], 'P_null_le_eye': float((v <= eyeE).mean()),
                          'null_fit0': int((v == 0).sum()), 'null_fit_le2': int((v <= 2).sum()),
                          'eye_max_prefix': eyeP, 'null_prefix_median': float(np.median(p)),
                          'null_prefix_max': int(p.max()), 'P_null_prefix_ge_eye': float((p >= eyeP).mean())}
    for ci, c in enumerate(cells):
        for li, l in enumerate(labs):
            if l not in eye['cells'][c]['tests']:
                continue
            e = eye['cells'][c]['tests'][l]
            nv = minE[:, ci, li]
            nw = wst[:, ci, li]
            out['per_cell'].setdefault(c + ':' + l, {})[which] = {
                'eye_minE': e['minE'], 'null_med': float(np.median(nv)), 'null_min': int(nv.min()),
                'P_le': float((nv <= e['minE']).mean()), 'eye_wstar': e['wstar'],
                'null_wstar_med': float(np.median(nw)), 'null_wstar_min': int(nw.min()),
                'P_w_le': float((nw <= e['wstar']).mean())}
json.dump(out, open(L.OUT / 'summary.json', 'w'), indent=1)
print(json.dumps(out['menu'], indent=1))
lowP = sorted(((v2['P_le'], k, w) for k, v in out['per_cell'].items() for w, v2 in v.items()))[:6]
print('smallest per-cell P(null minE <= eye):', lowP)
lowW = sorted(((v2['P_w_le'], k, w) for k, v in out['per_cell'].items() for w, v2 in v.items()))[:6]
print('smallest per-cell P(null W* <= eye):', lowW)
print('n per-cell comparisons', sum(len(v) for v in out['per_cell'].values()))
