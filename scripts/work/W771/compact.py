"""W771: compact the plant outputs into results/work/W771/plants_summary.json (per-arm summaries, mean profiles,
per-plant verdict and key numbers)."""
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w771lib as L

out = {}
for arm in 'abc':
    for lang in ('EN', 'FI'):
        f = L.OUT / f'plants_{arm}_{lang}.json'
        if not f.exists():
            continue
        d = json.loads(f.read_text())
        s = d['summary']
        pl = d['plants']
        ex = np.array([np.array(p['E']) - np.array(p['n1_mean']) for p in pl])
        exa = np.array([np.array(p['E']) - np.array(p['analytic']) for p in pl])
        s['mean_profile_excess'] = [round(x, 6) for x in ex.mean(0)]
        s['excess_L0_L1_3_L4_30'] = [round(float(ex[:, 0].mean()), 6), round(float(ex[:, 1:4].mean()), 6),
                                     round(float(ex[:, 4:].mean()), 6)]
        s['excess_vs_analytic_L0_L1_3_L4_30'] = [round(float(exa[:, 0].mean()), 6), round(float(exa[:, 1:4].mean()), 6),
                                                 round(float(exa[:, 4:].mean()), 6)]
        s['rank0_first_share'] = float(np.mean([p['rank0'] == 1 for p in pl]))
        s['Z0_median'] = float(np.median([p['Z0'] for p in pl]))
        s['z0_vs_n1_median'] = float(np.median([(p['E0'] - p['n1_E0_mean']) / p['n1_E0_sd'] for p in pl]))
        s['kept_median'] = float(np.median([p['kept'] for p in pl]))
        s['plants'] = [dict(v=p['verdict'], E0=round(p['E0'], 6), Z0=round(p['Z0'], 3), rank0=p['rank0'],
                            S3=round(p['S3'], 6), n1E0=round(p['n1_E0_mean'], 6), n1E0sd=round(p['n1_E0_sd'], 6),
                            kept=p['kept']) for p in pl]
        out[f'{arm}_{lang}'] = s
json.dump(out, open(L.OUT / 'plants_summary.json', 'w'), indent=0)
for k, s in out.items():
    print(k, s.get('ncls'), s['verdicts'], 'clock', s['clock_share'], 'ex', s['excess_L0_L1_3_L4_30'],
          'rank1', s['rank0_first_share'], 'zmed', round(s['z0_vs_n1_median'], 2), 'Z0med', round(s['Z0_median'], 2),
          'kept', s['kept_min'], s['kept_median'])
