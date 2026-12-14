"""W765 fork (resync) test on planted text + M-reader descriptive counts. Seed 7650 (fork), 7651 (M nulls)."""
import json
import os
import random
import statistics
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w765lib as L  # noqa: E402
import w721lib  # noqa: E402

t0 = time.time()
OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "out")
NTR = int(os.environ.get("W765_NTR", "2000"))
NM = int(os.environ.get("W765_NM", "199"))
eyes = L.load_eyes()
DK = L.decks()

# eye fork values (sanity): (pair, first diff c, Q, expected X)
def eye_x(a, b, f, Q):
    ga, gb = eyes[a][f:], eyes[b][f:]
    return L.x_q(ga, gb, Q)


eyef = {"E1/W1 c25 Q4": eye_x(0, 1, 25, 4), "E1/W1 c33 Q13": eye_x(0, 1, 33, 13),
        "E4/E5 c21 Q3": eye_x(6, 8, 21, 3), "E4/E5 c28 Q3": eye_x(6, 8, 28, 3)}
assert list(eyef.values()) == [4, 4, 4, 1], eyef

rng = random.Random(7650)
fork = {}
for dn, B in DK.items():
    for fn, st in (("c1", 1), ("c3", 3)):
        for lang in ("EN27", "FI30"):
            for k in (1, 2, 3, 4):
                xs = {3: [], 4: [], 13: []}
                for _ in range(NTR):
                    r = L.fork_trial(rng, lang, k, B, st)
                    for Q in xs:
                        xs[Q].append(r[Q])
                n = len(xs[4])
                fork["%s/%s/%s/k%d" % (dn, fn, lang, k)] = {
                    "median_X4": statistics.median(xs[4]),
                    "share_X4_le4": sum(x <= 4 for x in xs[4]) / n,
                    "share_X4_eq_k": sum(x == k for x in xs[4]) / n,
                    "share_X4_eq_k1": sum(x == k + 1 for x in xs[4]) / n,
                    "share_X4_censored": sum(x > 40 for x in xs[4]) / n,
                    "share_X13_le4": sum(x <= 4 for x in xs[13]) / n,
                    "share_X3_le4": sum(x <= 4 for x in xs[3]) / n,
                    "share_X3_le1": sum(x <= 1 for x in xs[3]) / n,
                    "X4_hist": {str(v): xs[4].count(v) for v in sorted(set(xs[4]))},
                }
        print("fork", dn, fn, time.time() - t0, flush=True)

# M readers descriptive: K_rank on same cells, eyes vs NM head-permuted decks
cl = L.cells(eyes)
mres = {}
mrng = random.Random(7651)
heads = []
for _ in range(NM):
    h = list(DK["D"][:74])
    mrng.shuffle(h)
    heads.append(h + DK["D"][74:])


def m_krank(B, frame):
    R = []
    for m in eyes:
        ys, fail = w721lib.y_machine(B, m, frame)
        st = 3 if frame.startswith("F2") else 1
        R.append({st + t: y for t, y in enumerate(ys)})
    k = n = 0
    for p, q, c, w in cl:
        if w or c not in R[p] or c not in R[q]:
            continue
        n += 1
        k += R[p][c] == R[q][c]
    return k, n


for frame in ("F2U0", "F2U1", "F3U0", "F3U1"):
    nulls = [m_krank(B, frame)[0] for B in heads]
    for dn, B in DK.items():
        k, n = m_krank(B, frame)
        mres["%s/%s" % (dn, frame)] = {"K_rank_other": k, "cells_with_ranks": n,
                                       "null_mean": statistics.mean(nulls), "null_p_ge": (1 + sum(x >= k for x in nulls)) / (NM + 1)}
    print("M", frame, time.time() - t0, flush=True)

json.dump({"eye_forks": eyef, "fork": fork, "M_descriptive": mres, "seconds": time.time() - t0},
          open(os.path.join(OUT, "fork.json"), "w"), indent=1)
print("done", time.time() - t0)
