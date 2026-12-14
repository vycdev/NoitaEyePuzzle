"""W772 fork side for G(c): header edit model (20 shared letters, k = 1..4 different letters at offset 20, 60 shared
after), random balanced kappa and random tables per trial; readers SD D c1, M D F3U1, M D F3U0, RF c3.
p1 = P(equal glyph at the first re-agreed letter, offset 20+k); h = P(equal at t | unequal at t-1), t > 20+k.
Usage: python -I fork.py [trials] [c,c,...]"""
import json
import os
import random
import sys
import time
from multiprocessing import Pool

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w772lib as X  # noqa: E402

OUT = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "out")
READERS = ("SD", "F3U1", "F3U0", "RF")
BURN, CONT = 20, 60


def encode(reader, B, pos, xs, kap, tabs):
    out = []
    if reader == "SD":
        prev = B[0]
        for t, x in enumerate(xs):
            y = tabs(t, kap[prev])[x]
            g = B[y] if y < pos[prev] else B[y + 1]
            out.append(g)
            prev = g
    elif reader == "RF":
        prev = 5
        for t, x in enumerate(xs):
            g = tabs(t, kap[prev])[x]
            out.append(g)
            prev = g
    else:
        rotate = reader.endswith("U1")
        slot = list(B)
        for t, x in enumerate(xs):
            r = tabs(t, kap[slot[0]])[x] + 1
            g = slot[r]
            slot[0], slot[r] = g, slot[0]
            if rotate:
                kk = r % 82
                if kk:
                    tail = slot[1:]
                    slot = [slot[0]] + tail[kk:] + tail[:kk]
            out.append(g)
    return out


def cell(task):
    reader, c, lang, k, n = task
    rng = random.Random("W772/fork/%s/c%d/%s/k%d" % (reader, c, lang, k))
    bk = X.L.book(lang)
    A = len(X.L.ALPHA[lang])
    B = X.DK["D"]
    pos = X.L.inv(B)
    Lp = BURN + k + CONT
    p1 = hz_n = hz_k = 0
    x4 = []
    for _ in range(n):
        s0 = rng.randrange(0, len(bk) - Lp)
        la = bk[s0:s0 + Lp]
        lb = list(la)
        for i in range(BURN, BURN + k):
            lb[i] = rng.choice([v for v in range(A) if v != la[i]])
        kap = X.kappa_random(rng, c)
        tabs = X.Tables(rng, A, 83 if reader == "RF" else 82)
        ga = encode(reader, B, pos, la, kap, tabs)
        gb = encode(reader, B, pos, lb, kap, tabs)
        assert ga[:BURN] == gb[:BURN] and ga[BURN] != gb[BURN]
        p1 += ga[BURN + k] == gb[BURN + k]
        for t in range(BURN + k + 1, Lp):
            if ga[t - 1] != gb[t - 1]:
                hz_n += 1
                hz_k += ga[t] == gb[t]
        x4.append(X.L.x_q(ga, gb, 4))
    x4.sort()
    return "%s/c%d/%s/k%d" % (reader, c, lang, k), {
        "p1": p1 / n, "hazard": hz_k / hz_n if hz_n else None, "hazard_n": hz_n,
        "x4_median": x4[n // 2], "x4_le4": sum(v <= 4 for v in x4) / n, "x4_censored": sum(v > 40 for v in x4) / n}


if __name__ == "__main__":
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    cs = [int(v) for v in sys.argv[2].split(",")] if len(sys.argv) > 2 else list(X.CS)
    tasks = [(r, c, lang, k, n) for r in READERS for c in cs for lang in X.LANGS for k in (1, 2, 3, 4)]
    t0 = time.time()
    res = {"n": n, "cells": {}}
    with Pool(2) as pool:
        for key, v in pool.imap_unordered(cell, tasks):
            res["cells"][key] = v
    for r in READERS:
        for c in cs:
            vals = [res["cells"]["%s/c%d/%s/k%d" % (r, c, lang, k)] for lang in X.LANGS for k in (1, 2, 3, 4)]
            pr = max(max(v["p1"], v["hazard"] or 0) for v in vals)
            res.setdefault("bound", {})["%s/c%d" % (r, c)] = {"p_ret": pr, "bound8": pr ** 8,
                                                             "p1_range": [min(v["p1"] for v in vals), max(v["p1"] for v in vals)],
                                                             "x4_le4_k1": [v["x4_le4"] for v in vals[::4]]}
            print(r, c, res["bound"]["%s/c%d" % (r, c)], flush=True)
    res["seconds"] = round(time.time() - t0, 1)
    json.dump(res, open(os.path.join(OUT, "fork.json"), "w"), indent=1)
