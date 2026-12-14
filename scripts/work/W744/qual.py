"""W744 qualification (before the rule is applied): Emax replay, physical ranks, tiny exact probabilities, plants."""
import itertools
import json
import os
import random
import sys
import time

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w744lib as X  # noqa: E402
W, L = X.W, X.L

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
res = {}
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)

# (1) E(frame) recomputed equals W735's published eye.json ---------------------------------------------------
pub = json.load(open(os.path.join(os.environ["W720_IN"], "w735_eye.json")))
E = {}
for b, st in W.FRAMES:
    fe = X.frame_E(decks[b], st, wires, MP)
    assert fe == pub["eye_E"][f"{b}/c{st}"], (b, st)
    E[f"{b}/c{st}"] = max(fe.values())
assert E == pub["eye_Emax"]
res["Emax"] = E

# (2) SD ranks on compared clocks by physical deletion lists ---------------------------------------------------
for b, st in W.FRAMES:
    B = decks[b]
    ys = X.sd_ranks(B, wires, st)
    for p, q, t in X.comparisons(st):
        for r in (p, q):
            c = t + st
            prev = wires[r][c - 1] if c - 1 >= st else (B[0] if st == 1 else 5)
            lst = [g for g in B if g != prev]
            assert lst.index(wires[r][c]) == ys[r][t]
res["physical_ranks_ok"] = True

# (3) tiny exact row probabilities ------------------------------------------------------------------------------
rng = random.Random(7441)
tiny = {"instances": 0, "rejects": 0, "max_ratio": 0.0, "bfs_agree": 0}
for it in range(700):
    N = rng.choice([3, 4, 5])
    A = rng.choice([2, 3]) if N > 3 else 2
    nrows = rng.choice([1, 2, 3]) if A == 3 else rng.choice([1, 2, 3, 4])
    verts = [r * (A + 1) + x for r in range(nrows) for x in range(A)]
    m = rng.randint(1, 6)
    av, bv, eq = [], [], []
    for _ in range(m):
        a, b = rng.choice(verts), rng.choice(verts)
        if rng.random() < .05:
            b = a
        av.append(a)
        bv.append(b)
        eq.append(rng.random() < .35)
    rej, merges = X.eval_packet(av, bv, eq, A)
    rej2, merges2 = X.eval_packet_bfs(av, bv, eq, A)
    assert (rej is None) == (rej2 is None) and (rej is not None or merges == merges2), (av, bv, eq, rej, rej2)
    tiny["bfs_agree"] += 1
    inj = list(itertools.permutations(range(N), A))
    good = tot = 0
    for tab in itertools.product(inj, repeat=nrows):
        tot += 1
        val = lambda v: tab[v // (A + 1)][v % (A + 1)]  # noqa: E731
        if all((val(a) == val(b)) == e for a, b, e in zip(av, bv, eq)):
            good += 1
    pr = good / tot
    if rej is not None:
        assert good == 0, (av, bv, eq, rej)
        tiny["rejects"] += 1
    else:
        bnd = (N + 1 - A) ** (-merges)
        assert pr <= bnd + 1e-12, (pr, bnd, av, bv, eq)
        tiny["max_ratio"] = max(tiny["max_ratio"], pr / bnd)
    tiny["instances"] += 1
res["tiny_exact"] = tiny
print("tiny", tiny, round(time.time() - t0, 1))

# (4) forward plants ------------------------------------------------------------------------------------------------
prng = random.Random(7442)
mapnames = [k for k in MP if k != "U"]
plants = {"n": 0, "merges_hist": {}, "collision_plants": 0, "reused_plants": 0}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        comps = X.comparisons(st)
        _, pk = X.make_packets(prng, codes, A, lengths, st, 3)
        for law in X.LAWS:
            for d in X.DEPTHS:
                for b in ("D9", "D"):
                    for k in range(3):
                        pan = [list(map(int, pk[law][p][k])) for p in range(9)]
                        for mode in (("plain", "collide", "reuse") if law == "single" else ("plain", "collide")):
                            pan2 = [list(x) for x in pan]
                            tab = X.Table(prng, A)
                            if mode == "reuse":
                                # make E1 (and W1 copy) periodic with period 8 over c(25-d)..c(33+d), equal W1 edit letters
                                lo, hi = 25 - d - st, 36 + d - st
                                for t in range(lo + 8, hi + 1):
                                    pan2[X.E1][t] = pan2[X.E1][t - 8]
                                for t in range(0, 49 - st + 1):
                                    pan2[X.W1][t] = pan2[X.E1][t]
                                for c0 in (25, 33):
                                    cs = range(c0, c0 + 4) if law == "run" else [c0]
                                    for c in cs:
                                        t = c - st
                                        o = pan2[X.E1][t]
                                        pan2[X.W1][t] = (o + 1 + (c - c0)) % A if (o + 1 + (c - c0)) % A != o else (o + 2) % A
                                for p in (X.E2,):
                                    for t in range(0, 24 - st + 1):
                                        pan2[p][t] = pan2[X.E1][t]
                            if mode in ("collide", "reuse"):
                                # force T(E1 input) == T(W1 input) at clock c25+d (single) / c28+d (run): inside window
                                c = (25 + d if law == "single" else 28 + d)
                                t = c - st

                                def hist(xs, t):
                                    return tuple(A if t - d + i < 0 else xs[t - d + i] for i in range(d))
                                h1, x1 = hist(pan2[X.E1], t), pan2[X.E1][t]
                                h2, x2 = hist(pan2[X.W1], t), pan2[X.W1][t]
                                assert h1 != h2
                                v = tab.z(h1, x1)
                                row = tab.row(h2)
                                j = row.index(v) if v in row else None
                                if j is None:
                                    row[x2] = v
                                else:
                                    row[j], row[x2] = row[x2], row[j]
                            name = prng.choice(mapnames)
                            F = MP[name][0]
                            wr, zs = X.encrypt_packet(pan2, d, A, tab, F, decks[b], st)
                            # decode check: SD trace and unmasking return z
                            ys = X.sd_ranks(decks[b], wr, st)
                            for p in range(9):
                                assert list(W.unmask(ys[p], MP[name][1])) == zs[p]
                            eq = X.eq_pattern(decks[b], wr, st)
                            arr = [np.array([x]) for x in pan2]
                            a, bb = X.comp_codes(arr, d, A, comps)
                            av, bv = a[0].tolist(), bb[0].tolist()
                            rej, merges = X.eval_packet(av, bv, list(eq), A)
                            rej2, merges2 = X.eval_packet_bfs(av, bv, list(eq), A)
                            assert rej is None and rej2 is None and merges == merges2, (lang, st, law, d, b, mode, rej)
                            # the planted table satisfies every union and forbid
                            zc = {}
                            for (p, q, t), x, y in zip(comps, av, bv):
                                zc[x] = zs[p][t]
                                zc[y] = zs[q][t]
                            for x, y, e in zip(av, bv, eq):
                                assert (zc[x] == zc[y]) == e
                            # expected merges: distinct inputs minus distinct (z value, component) classes via unions
                            if mode in ("collide", "reuse"):
                                assert merges >= 1
                                plants["collision_plants"] += 1
                            if mode == "reuse":
                                # the colliding pair appears at two clocks (c and c+8) yet costs once
                                cc = (25 + d if law == "single" else 28 + d) - st
                                pairs = [(x, y) for (p, q, t), x, y, e in zip(comps, av, bv, eq)
                                         if e and x != y and p == X.E1 and q == X.W1 and t in (cc, cc + 8)]
                                assert len(pairs) == 2 and pairs[0] == pairs[1], (pairs, lang, st, law, d, b, [(t, x, y, e) for (p, q, t), x, y, e in zip(comps, av, bv, eq) if p == X.E1 and q == X.W1 and t in (cc, cc + 8)])
                                plants["reused_plants"] += 1
                            plants["n"] += 1
                            key = f"{mode}/d{d}"
                            plants["merges_hist"].setdefault(key, {})
                            plants["merges_hist"][key][merges] = plants["merges_hist"][key].get(merges, 0) + 1
res["plants"] = plants
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/qual.json", "w"), indent=1)
print(json.dumps(res, indent=1))
