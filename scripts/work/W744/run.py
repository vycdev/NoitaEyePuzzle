"""W744 main run: packets, repeat screen, fork bounds on the eyes, fixed rule, nulls, planted controls, DP."""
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
NPK = int(os.environ.get("W744_NPK", "1999"))
NNULL = int(os.environ.get("W744_NNULL", "199"))
NPLANT = int(os.environ.get("W744_NPLANT", "10"))
t0 = time.time()
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)
FR = [(b, st) for b, st in W.FRAMES]
res = {"npk": NPK}


def log(*a):
    print(f"[{time.time() - t0:7.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- packets, R_d, input codes (no eye glyphs)
rng = random.Random(744)
PK, R, CODES, ALEN = {}, {}, {}, {}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    ALEN[lang] = A
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        offs, pk = X.make_packets(rng, codes, A, lengths, st, NPK)
        comps = X.comparisons(st)
        for law in X.LAWS:
            pan = pk[law]
            PK[(lang, st, law)] = pan
            # copy/edit law sanity
            for src, dst, last in X.COPIES:
                m = last - st + 1
                diff = (pan[src][:, :m] != pan[dst][:, :m])
                cols = sorted({t + st for t in np.nonzero(diff.any(0))[0]})
                exp = sorted({c for p, cs in X.SITES[law] if p == dst for c in cs if c <= last})
                assert cols == exp and diff[:, [c - st for c in exp]].all(), (lang, st, law, src, dst, cols, exp)
            for d in X.DEPTHS:
                R[(lang, st, law, d)] = X.pair_counts_rowwise(pan, d + 3, A)
                if d <= 5:
                    assert (R[(lang, st, law, d)] == W.pair_counts(pan, d + 3, A)).all()
                CODES[(lang, st, law, d)] = X.comp_codes(pan, d, A, comps)
log("packets, R_d and codes done")

# independent R on the first 100 packets per (lang, start, law, d)
nchk = 0
for (lang, st, law, d), r in R.items():
    pan = PK[(lang, st, law)]
    for k in range(min(100, NPK)):
        seqs = [list(map(int, p[k])) for p in pan]
        assert X.repeat_count_sorted(seqs, d + 3) == r[k]
        nchk += 1
res["independent_R_checked_packets"] = nchk
log("independent R ok", nchk)
res["R_summary"] = {f"{k[0]}/c{k[1]}/{k[2]}/d{k[3]}": {"min": int(v.min()), "median": float(np.median(v)),
                                                      "max": int(v.max())} for k, v in R.items()}

# ---------------------------------------------------------------- eye: E(frame), rank patterns
EYE_E = {f"{b}/c{st}": max(X.frame_E(decks[b], st, wires, MP).values()) for b, st in FR}
assert EYE_E == {"D9/c1": 4, "D9/c3": 2, "D/c1": 6, "D/c3": 5}
EYE_EQ = {f"{b}/c{st}": X.eq_pattern(decks[b], wires, st) for b, st in FR}
res["eye_E"] = EYE_E
res["eye_rank_unequal_clocks"] = {
    k: sorted({f"{W.PANELS[p]}/{W.PANELS[q]}:c{t + int(k[-1])}" for (p, q, t), e in zip(X.comparisons(int(k[-1])), v)
               if not e}, key=lambda s: (s.split(':')[0], int(s.split(':c')[1]))) for k, v in EYE_EQ.items()}

CACHE = {}


def costs(lang, st, law, d, pattern):
    key = (lang, st, law, d, pattern)
    if key not in CACHE:
        a, b = CODES[(lang, st, law, d)]
        CACHE[key] = X.fork_costs(a, b, pattern, ALEN[lang])
    return CACHE[key]


def cell_stats(lang, b, st, law, d, pattern, E):
    m = costs(lang, st, law, d, pattern)
    A = ALEN[lang]
    bnd = X.bound(m, A)
    rep = R[(lang, st, law, d)] <= E
    return {"joint": float(np.mean(bnd * rep)), "repeat_alone": float(np.mean(rep)), "fork_alone": float(np.mean(bnd)),
            "n_reject": int((m < 0).sum()), "merges_min": int(m[m >= 0].min()) if (m >= 0).any() else None,
            "merges_hist": {int(k): int(v) for k, v in zip(*np.unique(m, return_counts=True))}}


def all_cells(E_by_frame, EQ_by_frame):
    out = {}
    for d in X.DEPTHS:
        for lang in L.LANGS:
            for b, st in FR:
                for law in X.LAWS:
                    out[f"d{d}/{lang}/{b}/c{st}/{law}"] = cell_stats(lang, b, st, law, d, EQ_by_frame[f"{b}/c{st}"],
                                                                     E_by_frame[f"{b}/c{st}"])
    return out


eye_cells = all_cells(EYE_E, EYE_EQ)
res["eye_cells"] = eye_cells
flags = {}
for d in X.DEPTHS:
    vals = [v["joint"] for k, v in eye_cells.items() if k.startswith(f"d{d}/")]
    assert len(vals) == 16
    flags[f"d{d}"] = {"max_joint": max(vals), "min_joint": min(vals), "poorly_supported": bool(max(vals) <= .001),
                      "max_repeat_alone": max(v["repeat_alone"] for k, v in eye_cells.items() if k.startswith(f"d{d}/")),
                      "max_fork_alone": max(v["fork_alone"] for k, v in eye_cells.items() if k.startswith(f"d{d}/"))}
res["flags"] = flags
log("eye flags", json.dumps(flags))

# independent component replay (BFS) on every eye packet
nb = 0
for d in X.DEPTHS:
    for lang in L.LANGS:
        A = ALEN[lang]
        for b, st in FR:
            pat = EYE_EQ[f"{b}/c{st}"]
            for law in X.LAWS:
                a, bb = CODES[(lang, st, law, d)]
                m = costs(lang, st, law, d, pat)
                for k in range(a.shape[0]):
                    rej, mm = X.eval_packet_bfs(a[k].tolist(), bb[k].tolist(), list(pat), A)
                    assert (rej is None) == (m[k] >= 0) and (rej is not None or mm == m[k]), (d, lang, b, st, law, k)
                    nb += 1
res["bfs_replay_packets"] = nb
log("BFS replay ok", nb)

# ---------------------------------------------------------------- supplementary DP: any letter-difference pattern
def dp_bits(eq, ne, start, n, d, refined):
    INF = 10 ** 9
    EQ, NE = set(eq), set(ne)
    full = (1 << (d + 1)) - 1
    cost = {0: 0}
    for c in range(start, n):
        new = {}
        for m, v in cost.items():
            for bit in (0, 1):
                m2 = ((m << 1) | bit) & full
                if c in NE and m2 == 0:
                    continue
                if refined and c in EQ and m2 == 1:
                    continue  # only the current letter differs: same row, injective -> impossible
                v2 = v + (1 if (c in EQ and m2) else 0)
                if v2 < new.get(m2, INF):
                    new[m2] = v2
        cost = new
    return min(cost.values()) if cost else None


def dp_exhaustive(eq, ne, start, n, d):
    best = None
    for mask in range(1 << (n - start)):
        D = {start + i for i in range(n - start) if mask >> i & 1}
        ok, cst = True, 0
        for c in range(start, n):
            win = {j for j in D if c - d <= j <= c}
            if c in ne and not win:
                ok = False
                break
            if c in eq and win:
                if win == {c}:
                    ok = False
                    break
                cst += 1
        if ok:
            best = cst if best is None else min(best, cst)
    return best


rng_t = random.Random(7445)
for _ in range(300):
    n = rng_t.randint(3, 13)
    lab = [rng_t.choice("EEN") for _ in range(n)]
    eq = [c for c in range(n) if lab[c] == "E"]
    ne = [c for c in range(n) if lab[c] == "N"]
    d = rng_t.randint(0, 4)
    assert dp_bits(eq, ne, 0, n, d, True) == dp_exhaustive(eq, ne, 0, n, d)
dp = {}
for b, st in FR:
    pat = EYE_EQ[f"{b}/c{st}"]
    comps = X.comparisons(st)
    for (p, q, last) in ((X.E1, X.W1, 49), (X.E4, X.E5, 31)):
        cl = [(t, e) for (pp, qq, t), e in zip(comps, pat) if pp == p and qq == q]
        eq = [t for t, e in cl if e]
        ne = [t for t, e in cl if not e]
        n = last - st + 1
        row = {}
        for d in range(0, 11):
            r1 = dp_bits(eq, ne, 0, n, d, True)
            r0 = dp_bits(eq, ne, 0, n, d, False)
            assert r0 is not None and (r1 is None or r1 >= r0)
            row[d] = {"refined": r1, "plain": r0}
        dp[f"{b}/c{st}/{W.PANELS[p]}-{W.PANELS[q]}"] = row
res["dp_min_collisions_any_differences"] = dp
log("dp done")

# ---------------------------------------------------------------- null (a): random-head decks
ctl = L.control_decks(NNULL, 744)
nullA = {k: [] for k in eye_cells}
for i, rep in enumerate(ctl):
    E_ = {f"{b}/c{st}": max(X.frame_E(rep[b], st, wires, MP).values()) for b, st in FR}
    EQ_ = {f"{b}/c{st}": X.eq_pattern(rep[b], wires, st) for b, st in FR}
    cells = all_cells(E_, EQ_)
    for k, v in cells.items():
        nullA[k].append(v["joint"])
    if i % 50 == 0:
        log("null A", i, len(CACHE))
log("null A done", len(CACHE))

# ---------------------------------------------------------------- null (b): shuffled glyphs outside compared spans
rng_s = random.Random(7443)
nullB = {k: [] for k in eye_cells}
nB_E = {f"{b}/c{st}": [] for b, st in FR}
for i in range(NNULL):
    E_, EQ_ = {}, {}
    for b, st in FR:
        B = decks[b]
        fp = W.first_prev(B, st)
        wr = []
        for p, w in enumerate(wires):
            keep_last = max(X.KEEP.get(p, 2), 2)
            fixed = list(w[:keep_last + 1])
            mov = list(w[keep_last + 1:])
            while True:
                rng_s.shuffle(mov)
                full = fixed + mov
                if all(x != y for x, y in zip(full, full[1:])):
                    break
            wr.append(full)
        E_[f"{b}/c{st}"] = max(X.frame_E(B, st, wr, MP).values())
        EQ_[f"{b}/c{st}"] = X.eq_pattern(B, wr, st)
        assert EQ_[f"{b}/c{st}"] == EYE_EQ[f"{b}/c{st}"]
        nB_E[f"{b}/c{st}"].append(E_[f"{b}/c{st}"])
    cells = all_cells(E_, EQ_)
    for k, v in cells.items():
        nullB[k].append(v["joint"])
log("null B done")


def summ(v, eye):
    v = np.array(v)
    return {"min": float(v.min()), "median": float(np.median(v)), "max": float(v.max()),
            "frac_le_.001": float(np.mean(v <= .001)), "n_ge_eye": int((v >= eye).sum()),
            "p_high": (1 + int((v >= eye).sum())) / (1 + len(v))}


res["null_random_decks"] = {k: summ(v, eye_cells[k]["joint"]) for k, v in nullA.items()}
res["null_shuffled_glyphs"] = {k: summ(v, eye_cells[k]["joint"]) for k, v in nullB.items()}
res["null_shuffled_glyphs_E"] = {k: {"min": int(min(v)), "median": float(np.median(v)), "max": int(max(v))}
                                 for k, v in nB_E.items()}
for nm, nd in (("random_decks", nullA), ("shuffled_glyphs", nullB)):
    res[f"null_{nm}_flags"] = {}
    for d in X.DEPTHS:
        reps = np.array([[nd[k][i] for k in eye_cells if k.startswith(f"d{d}/")] for i in range(NNULL)])
        res[f"null_{nm}_flags"][f"d{d}"] = {"n_flagged": int((reps.max(1) <= .001).sum()), "of": NNULL}

# ---------------------------------------------------------------- null (c): planted Kalevala texts
prng = random.Random(7444)
mapnames = [k for k in MP if k != "U"]
planted = {}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        for law in X.LAWS:
            for d in X.DEPTHS:
                for b in ("D9", "D"):
                    vals = []
                    for k in range(NPLANT):
                        _, pk = X.make_packets(prng, codes, A, lengths, st, 1)
                        pan = [list(map(int, pk[law][p][0])) for p in range(9)]
                        tab = X.Table(prng, A)
                        name = prng.choice(mapnames)
                        wr, zs = X.encrypt_packet(pan, d, A, tab, MP[name][0], decks[b], st)
                        E_ = max(X.frame_E(decks[b], st, wr, MP).values())
                        pat = X.eq_pattern(decks[b], wr, st)
                        s = cell_stats(lang, b, st, law, d, pat, E_)
                        vals.append({"E": E_, "mask": name, **{kk: s[kk] for kk in ("joint", "repeat_alone",
                                                                                  "fork_alone", "n_reject")}})
                    planted[f"d{d}/{lang}/{b}/c{st}/{law}"] = vals
    log("planted", lang)
res["planted"] = {k: {"joint_min": min(v["joint"] for v in vs), "joint_median": float(np.median([v["joint"] for v in vs])),
                      "n_joint_le_.001": sum(v["joint"] <= .001 for v in vs), "n": len(vs),
                      "fork_alone_min": min(v["fork_alone"] for v in vs),
                      "E_range": [min(v["E"] for v in vs), max(v["E"] for v in vs)]} for k, vs in planted.items()}
res["planted_flags"] = {}
for d in X.DEPTHS:
    keys = [k for k in planted if k.startswith(f"d{d}/")]
    nflag = sum(all(planted[k][i]["joint"] <= .001 for k in keys) for i in range(NPLANT))
    res["planted_flags"][f"d{d}"] = {"plant_sets_flagged_all16": nflag, "of": NPLANT,
                                     "cells_le_.001": sum(v["joint"] <= .001 for k in keys for v in planted[k]),
                                     "cells": len(keys) * NPLANT}
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/run.json", "w"), indent=1)
log("done")
print(json.dumps({k: res[k] for k in ("flags", "eye_E", "null_random_decks_flags", "null_shuffled_glyphs_flags",
                                      "planted_flags", "dp_min_collisions_any_differences")}, indent=1))
