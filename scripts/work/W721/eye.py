"""W721 eye run: 672 cells (12 rank rules x 2 k modes x 28 copy hypotheses) plus the W709 cumulative check."""
import json
import os
import sys
import time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w721lib as w
from controls import chance_log10

OUT = w.OUTDIR + "/"


def main():
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    msgs = w.load_messages()
    assert msgs == w.load_trigrams(), "JSON/CSV mismatch"
    assert all(m[i] != m[i + 1] for m in msgs for i in range(len(m) - 1))
    lengths = [len(m) for m in msgs]
    dk = w.decks()
    atl = w.atlas_pairs()
    H = w.hypotheses(atl)
    # coordinate checks against the atlas note table (P01 and P18 spot values) and literal runs
    assert atl["P01"][0] == ((0, 53), (2, 65)) and atl["P18"][0] == ((7, 34), (8, 33))
    for (a, c), (b, d) in w.RUN13 + w.RUN4:
        assert msgs[a][c] == msgs[b][d]
    assert msgs[0][36] != msgs[1][36] and msgs[0][50] != msgs[1][50] and msgs[0][25] != msgs[1][25]
    cells = []
    for dname in ("D9", "D"):
        B = dk[dname]
        for rule in w.YRULES:
            kind, frame = rule
            start = w.start_of(kind, frame)
            Lcap = max(lengths) - start - 1
            ys, fails = w.y_streams(B, msgs, rule)
            for kmode in ("const", "clock"):
                for hy, pairs in H.items():
                    r = w.solve_cell(pairs, start, ys, fails, kmode, Lcap)
                    cell = dict(deck=dname, rule="%s/%s" % rule, kmode=kmode, hyp=hy, status=r["status"])
                    if r["status"] != "ok":
                        cell["topread_clocks"] = [f for f in fails]
                        cells.append(cell)
                        continue
                    A, b = r.pop("_A"), r.pop("_b")
                    cell.update({k: v for k, v in r.items()})
                    L = r["minL"]
                    # independent boundary verification (explicit clock columns, pure python ranks)
                    ver = {}
                    if L is not None:
                        lc, ch = chance_log10(A, b, L)
                        cell["chance_log10"] = round(lc, 3)
                        cell["checks_at_minL"] = ch
                        ver["at_minL"] = all(w.consistent_explicit(pairs, start, ys, fails, kmode, L, p) for p in w.PRIMES)
                        if L > 0:
                            ver["below_minL"] = all(w.consistent_explicit(pairs, start, ys, fails, kmode, L - 1, p)
                                                    for p in w.PRIMES)
                        cell["verified"] = ver["at_minL"] and not ver.get("below_minL", False)
                    else:
                        Lc = A.shape[1]
                        certs = {}
                        okc = True
                        for p in w.PRIMES:
                            if r["minL_%d" % p] is None:
                                u = w.certificate(A, b, p)
                                good = u is not None and not ((u @ (A % p)) % p).any() and int(u @ (b % p)) % p != 0
                                certs[p] = {"verified": bool(good), "support": int((u % p != 0).sum()) if u is not None else 0}
                                okc &= good
                                okc &= not w.consistent_explicit(pairs, start, ys, fails, kmode, Lc, p)
                        cell["certificates"] = certs
                        cell["verified"] = bool(okc)
                    cells.append(cell)
    # W709 cumulative index check, SD, every coefficient 1
    cum = {}
    for dname in ("D9", "D"):
        B = dk[dname]
        for frame in ("c1", "c3"):
            start = 1 if frame == "c1" else 3
            ys, _ = w.y_streams(B, msgs, ("SD", frame))
            yE, yW = ys[0], ys[1]
            pref = []
            s = 0
            for c in range(25, 50):
                t = c - start
                s += yE[t] - yW[t]
                pref.append(s % 82)
            cum["%s/%s" % (dname, frame)] = {"prefix_c25..c49": pref, "sum_c25..37": pref[12],
                                             "equal_c38_49": [yE[c - start] == yW[c - start] for c in range(38, 50)]}
    json.dump({"cells": cells, "cumulative": cum, "elapsed": time.time() - t0}, open(OUT + "eye.json", "w"), indent=0)
    print("cells", len(cells), "elapsed", round(time.time() - t0, 1))


if __name__ == "__main__":
    main()
