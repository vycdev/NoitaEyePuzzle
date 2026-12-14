"""W755 qualification: E(frame) replay, physical ranks (W744), summary-code bijection, tiny exact probabilities on
summary-built inputs, forward plants of every rule/depth/language/start/law/deck."""
import itertools
import json
import os
import random
import sys
import time

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w755lib as Y  # noqa: E402
X, W, L = Y.X, Y.W, Y.L

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
res = {}
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)

# (1) E(frame) and physical ranks ---------------------------------------------------------------------------
pub = json.load(open(os.path.join(os.environ["W720_IN"], "w735_eye.json")))
E = {}
for b, st in W.FRAMES:
    fe = X.frame_E(decks[b], st, wires, MP)
    assert fe == pub["eye_E"][f"{b}/c{st}"], (b, st)
    E[f"{b}/c{st}"] = max(fe.values())
assert E == pub["eye_Emax"] == {"D9/c1": 4, "D9/c3": 2, "D/c1": 6, "D/c3": 5}
res["Emax"] = E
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
print("E/ranks ok", round(time.time() - t0, 1), flush=True)

# (2) summary codes: vectorised raw code <-> scalar summary is a bijection on sampled positions ------------------
rng = random.Random(7551)
nb = 0
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A, vow = Y.lang_params(lang)
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        _, pk = X.make_packets(rng, codes, A, lengths, st, 20)
        for rule in Y.RULES:
            for d in Y.DEPTHS:
                fwd, bwd = {}, {}
                for law in X.LAWS:
                    for p in range(9):
                        raw = Y.raw_summary(rule, pk[law][p], d, A, vow)
                        for k in range(20):
                            xs = list(map(int, pk[law][p][k]))
                            for t in rng.sample(range(len(xs)), min(13, len(xs))):
                                s = Y.scalar_summary(rule, xs, t, d, A, vow)
                                r = int(raw[k, t])
                                assert fwd.setdefault(r, s) == s and bwd.setdefault(s, r) == r, (rule, d, r, s)
                                nb += 1
res["summary_bijection_positions"] = nb
print("bijection ok", nb, round(time.time() - t0, 1), flush=True)

# (3) tiny exact probabilities on inputs produced by the four summaries ---------------------------------------
rng = random.Random(7552)
tiny = {"instances": 0, "rejects": 0, "skipped_too_many_rows": 0, "max_ratio": 0.0, "by_rule": {}}
while tiny["instances"] < 600:
    rule = Y.RULES[tiny["instances"] % 4]
    A = rng.choice([2, 3])
    vow = {0}
    N = 4 if A == 3 else rng.choice([3, 4])
    d = rng.choice([2, 3])
    n = rng.randint(3, 6)
    xs = [rng.randrange(A) for _ in range(n)]
    ys_ = list(xs)
    for t in rng.sample(range(n), rng.randint(0, 2)):
        ys_[t] = rng.randrange(A)
    i1 = Y.scalar_inputs(rule, xs, d, A, vow)
    i2 = Y.scalar_inputs(rule, ys_, d, A, vow)
    rows = {}
    for s, _ in i1 + i2:
        rows.setdefault(s, len(rows))
    lim = 4 if A == 2 else 3
    if len(rows) > lim:
        tiny["skipped_too_many_rows"] += 1
        continue
    av = [rows[s] * (A + 1) + x for s, x in i1]
    bv = [rows[s] * (A + 1) + x for s, x in i2]
    eq = [(a == b) or (rng.random() < .5 if rng.random() < .85 else False) for a, b in zip(av, bv)]
    if rng.random() < .1:
        eq[rng.randrange(n)] = False  # some trivial rejects too
    rej, merges = X.eval_packet(av, bv, eq, A)
    rej2, merges2 = X.eval_packet_bfs(av, bv, eq, A)
    assert (rej is None) == (rej2 is None) and (rej is not None or merges == merges2)
    inj = list(itertools.permutations(range(N), A))
    good = tot = 0
    for tab in itertools.product(inj, repeat=len(rows)):
        tot += 1
        if all((tab[a // (A + 1)][a % (A + 1)] == tab[b // (A + 1)][b % (A + 1)]) == e for a, b, e in zip(av, bv, eq)):
            good += 1
    pr = good / tot
    if rej is not None:
        assert good == 0
        tiny["rejects"] += 1
    else:
        bnd = (N + 1 - A) ** (-merges)
        assert pr <= bnd + 1e-12, (pr, bnd)
        tiny["max_ratio"] = max(tiny["max_ratio"], pr / bnd)
    tiny["by_rule"][rule] = tiny["by_rule"].get(rule, 0) + 1
    tiny["instances"] += 1
res["tiny_exact"] = tiny
print("tiny", tiny, round(time.time() - t0, 1), flush=True)

# (4) forward plants: every rule, depth, language, start, law, deck ---------------------------------------------
prng = random.Random(7553)
mapnames = [k for k in MP if k != "U"]
pl = {"n": 0, "merges_hist": {}, "R_true_le_E": 0}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A, vow = Y.lang_params(lang)
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        comps = X.comparisons(st)
        _, pk = X.make_packets(prng, codes, A, lengths, st, 1)
        for law in X.LAWS:
            pan = [list(map(int, pk[law][p][0])) for p in range(9)]
            for rule in Y.RULES:
                for d in Y.DEPTHS:
                    for b in ("D9", "D"):
                        tab = X.Table(prng, A)
                        name = prng.choice(mapnames)
                        wr, zs, ins = Y.encrypt_packet(rule, pan, d, A, vow, tab, MP[name][0], decks[b], st)
                        ys = X.sd_ranks(decks[b], wr, st)
                        for p in range(9):
                            assert list(W.unmask(ys[p], MP[name][1])) == zs[p]
                        eq = X.eq_pattern(decks[b], wr, st)
                        arr = [np.array([x]) for x in pan]
                        cds = Y.input_codes(rule, arr, d, A, vow)
                        a, bb = Y.comp_codes(cds, comps)
                        av, bv = a[0].tolist(), bb[0].tolist()
                        rej, merges = X.eval_packet(av, bv, list(eq), A)
                        rej2, merges2 = X.eval_packet_bfs(av, bv, list(eq), A)
                        assert rej is None and rej2 is None and merges == merges2, (lang, st, law, rule, d, b, rej)
                        sa, sb = Y.scalar_comp_codes(rule, pan, d, A, vow, comps)
                        r3, m3 = X.eval_packet(sa, sb, list(eq), A)
                        assert r3 is None and m3 == merges
                        zc = {}
                        for (p, q, t), x, y in zip(comps, av, bv):
                            zc[x] = zs[p][t]
                            zc[y] = zs[q][t]
                        for x, y, e in zip(av, bv, eq):
                            assert (zc[x] == zc[y]) == e
                        Rt = int(Y.triple_repeats(cds)[0])
                        assert Rt == Y.triple_repeats_scalar(ins)
                        Ep = max(X.frame_E(decks[b], st, wr, MP).values())
                        assert Rt <= Ep, (Rt, Ep, rule, d)
                        pl["R_true_le_E"] += 1
                        pl["n"] += 1
                        key = f"{rule}/d{d}"
                        pl["merges_hist"].setdefault(key, {})
                        pl["merges_hist"][key][merges] = pl["merges_hist"][key].get(merges, 0) + 1
    print("plants", lang, pl["n"], round(time.time() - t0, 1), flush=True)
res["plants"] = pl
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/qual.json", "w"), indent=1)
print(json.dumps({k: v for k, v in res.items() if k != "plants"}, indent=1))
print("plants n", pl["n"])
