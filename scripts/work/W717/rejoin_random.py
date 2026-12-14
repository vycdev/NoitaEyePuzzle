"""Context only: tau leading runs at c29/c37 for 100,000 uniformly random directories per cell (Random(717))."""
import json, random, sys
from collections import Counter
from pathlib import Path
import numpy as np
sys.path.insert(0, str(Path(__file__).resolve().parent))
import w717lib as w
from menu_b import CELLS, cell_tables, rejoin_test
rng = random.Random(717)
N = 100000
perms = np.array([rng.sample(range(83), 83) for _ in range(N)], dtype=np.uint8)
msgs = w.messages()
out = {}
for ci, (assign, stop, orient, start) in enumerate(CELLS):
    pos0, M, dm = cell_tables(assign, stop, orient, perms)
    l1, t1, l2, t2 = rejoin_test(msgs, start, pos0, M, dm)
    ok = (l1 != 255) & (l2 != 255)
    out['-'.join(map(str, (assign, stop, orient, start)))] = dict(
        valid=int(ok.sum()), lead29=dict(Counter(l1[ok].tolist())), lead37=dict(Counter(l2[ok].tolist())),
        tot37_max=int(t2[ok].max()))
agg29, agg37 = Counter(), Counter()
for v in out.values():
    agg29.update(v['lead29']); agg37.update(v['lead37'])
res = dict(directories=N, cells=16, lead29=dict(sorted(agg29.items())), lead37=dict(sorted(agg37.items())),
           all17=0 if 13 not in agg37 else None, per_cell=out)
(w.HERE / 'out' / 'rejoin_random.json').write_text(json.dumps(res, indent=1) + '\n')
print(json.dumps({k: res[k] for k in ('directories', 'lead29', 'lead37')}))
