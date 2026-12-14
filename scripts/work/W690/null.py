"""W690 context null: the same width/prefix statistics with random decks and tables (no claim).
python -I null.py <workdir> <replicas>"""
import json
import random
import sys
import time

import numpy as np

WD = sys.argv[1]
REPS = int(sys.argv[2])
LO, HI = int(sys.argv[3]), int(sys.argv[4])
sys.path.insert(0, WD)
import w690lib as L  # noqa: E402

t0 = time.time()
vals = L.load_messages(WD + "/messages.json")
h_all, jj_all, valid = L.all_rows()
nrows = len(h_all)
ar = np.arange(nrows)
jv = jj_all < L.N
rng = random.Random(690)
out = []


def prefix_within(R):
    """Longest prefix whose distinct readers plus the preset h, j stay within A (first-occurrence form)."""
    n, T = R.shape
    first = np.full((n, L.N), T, dtype=np.int64)
    for t in range(T - 1, -1, -1):
        first[ar, R[:, t]] = t
    first[ar, h_all] = -1
    first[np.nonzero(jv)[0], jj_all[jv]] = -1
    srt = np.sort(first, 1)
    res = {}
    for A in (27, 30):
        res[A] = srt[:, A]  # time of the (A+1)-th distinct slot counting presets (presets sort first as -1)
    return res


def perm():
    p = list(range(L.N))
    rng.shuffle(p)
    return p


ALL = [[dict(X=perm(), U=perm(), V=perm()) for _ in range(2)] for _ in range(REPS)]
for rep in range(LO, HI):
    decks = ALL[rep]
    best = dict(W_min=99, L27_max=0, L30_max=0)
    for k in decks:
        for d in (1, -1):
            for form in L.FORMS:
                PU, PV = L.form_perm(k["U"], form), L.form_perm(k["V"], form)
                MU, MV = L.slot_map(PU, "gather"), L.slot_map(PV, "gather")
                for start in (1, 3):
                    bodies = [v[start:] for v in vals]
                    tr = L.forced_traces(bodies, k["X"], d, MU, MV, h_all, jj_all)
                    seen = np.zeros((nrows, L.N), dtype=bool)
                    for R in tr:
                        seen[ar[:, None], R] = True
                    seen[ar, h_all] = True
                    seen[np.nonzero(jv)[0], jj_all[jv]] = True
                    W = seen.sum(1)
                    best["W_min"] = min(best["W_min"], int(W[valid].min()))
                    for R in tr:
                        la = prefix_within(R)
                        best["L27_max"] = max(best["L27_max"], int(la[27][valid].max()))
                        best["L30_max"] = max(best["L30_max"], int(la[30][valid].max()))
    best["rep"] = rep
    out.append(best)
    print(rep, best, round(time.time() - t0, 1), flush=True)
json.dump(out, open(WD + f"/null_{LO}_{HI}.json", "w"), indent=0)
