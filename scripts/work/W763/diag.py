"""W763 diagnostic (descriptive, after the main result): how many shared-row constraints does a crib pair create?
For a sample of eye stage-1 survivors (Random(7634), up to 2,000 per side), count (a) same-row clock pairs inside one
excerpt (E1 c..49, E4 c..31), (b) same-row clock pairs across an E1/E4 offset pair (random pairing), split into
rows that still contain the start sentinel (clock < 12) and full 12-class rows; (c) of the cross pairs, those at the
same clock. Usage: python -I diag.py OUT LANG"""
import json
import os
import random
import sys
from collections import Counter

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w763lib as V  # noqa: E402
W, L = V.W, V.L

OUT, LANG = sys.argv[1], sys.argv[2]
wires = L.load_wires()
decks = L.decks()
bk = V.Book(LANG)
rng = random.Random(7634)
res = {}
for b, st in (("D", 1), ("D", 3)):
    ys = V.ranks(decks[b], wires, st)
    ex = {}
    for side in ("E1", "E4"):
        K = V.fork_mask(ys, side, st)
        Lc = V.SIDES[side][2] - st + 1
        offs = [int(o) for o in bk.eligible(Lc)]
        rng.shuffle(offs)
        lst = []
        for o in offs:
            r = V.stage1(bk, o, K)
            if r[0] == "ok":
                lst.append(V.Excerpt(bk, side, st, o, r[1]))
                if len(lst) >= 2000:
                    break
        ex[side] = lst
    within = {s: [len(e.base_pairs) for e in ex[s]] for s in ex}
    within_eqx = {s: [sum(1 for t, u, same in e.base_pairs if same) for e in ex[s]] for s in ex}
    cross_early, cross_full, cross_sameclock, cross_eqx = [], [], [], []
    for e1, e4 in zip(ex["E1"], ex["E4"]):
        r4 = {}
        for t, h in enumerate(e4.h):
            r4.setdefault(h, []).append(t)
        ce = cf = cs = cx = 0
        for t, h in enumerate(e1.h):
            for u in r4.get(h, ()):
                if t < V.D:
                    ce += 1
                else:
                    cf += 1
                cs += t == u
                cx += e1.x[t] == e4.x[u]
        cross_early.append(ce)
        cross_full.append(cf)
        cross_sameclock.append(cs)
        cross_eqx.append(cx)
    res[f"{b}/c{st}"] = {
        "n": {s: len(v) for s, v in ex.items()},
        "within_same_row_pairs_mean": {s: float(np.mean(v)) for s, v in within.items()},
        "within_same_input_pairs_mean": {s: float(np.mean(v)) for s, v in within_eqx.items()},
        "cross_same_row_pairs_mean_sentinel_rows": float(np.mean(cross_early)),
        "cross_same_row_pairs_mean_full_rows": float(np.mean(cross_full)),
        "cross_same_row_same_clock_mean": float(np.mean(cross_sameclock)),
        "cross_same_input_pairs_mean": float(np.mean(cross_eqx)),
        "cross_same_input_pairs_hist": dict(sorted(Counter(cross_eqx).items())),
    }
    print(LANG, b, st, json.dumps(res[f"{b}/c{st}"]), flush=True)
json.dump(res, open(f"{OUT}/diag_{LANG}.json", "w"), indent=1)
