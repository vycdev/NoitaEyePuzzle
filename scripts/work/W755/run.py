"""W755 main run for one language: packets, repeat counts (two implementations), eye cells for 16 rules, nulls
(99 random-head decks, 99 shuffled-glyph controls), 20 forward plants per rule. Usage: python -I run.py OUT LANG"""
import json
import os
import random
import sys
import time

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w755lib as Y  # noqa: E402
X, W, L = Y.X, Y.W, Y.L

OUT = sys.argv[1]
LANG = sys.argv[2]
NPK = int(os.environ.get("W755_NPK", "1999"))
NNULL = int(os.environ.get("W755_NNULL", "99"))
NPLANT = int(os.environ.get("W755_NPLANT", "20"))
NCHK = int(os.environ.get("W755_NCHK", "50"))
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)
FR = list(W.FRAMES)
assert FR == [("D9", 1), ("D9", 3), ("D", 1), ("D", 3)]
res = {"lang": LANG, "npk": NPK, "nnull": NNULL, "nplant": NPLANT}


def log(*a):
    print(f"[{LANG} {time.time() - t0:7.1f}s]", *a, flush=True)


# ---------------------------------------------------------------- packets (same rng order as all four blocks)
rng = random.Random(755)
PK = {}
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    for st in (1, 3):
        lengths = W.eye_lengths(wires, st)
        offs, pk = X.make_packets(rng, codes, A, lengths, st, NPK)
        if lang == LANG:
            PK[st] = pk
A, vow = Y.lang_params(LANG)
log("packets")

R, CC = {}, {}
nchk = 0
for st in (1, 3):
    comps = X.comparisons(st)
    for law in X.LAWS:
        pan = PK[st][law]
        for rule in Y.RULES:
            for d in Y.DEPTHS:
                cds = Y.input_codes(rule, pan, d, A, vow)
                r = Y.triple_repeats(cds)
                a, b = Y.comp_codes(cds, comps)
                assert a.max() < 2 ** 31
                R[(rule, d, st, law)] = r
                CC[(rule, d, st, law)] = (a.astype(np.int32), b.astype(np.int32))
                for k in range(min(NCHK, NPK)):
                    seqs = [Y.scalar_inputs(rule, list(map(int, pan[p][k])), d, A, vow) for p in range(9)]
                    assert Y.triple_repeats_scalar(seqs) == r[k], (rule, d, st, law, k)
                    nchk += 1
    log("R/codes", st)
res["independent_R_checked_packets"] = nchk
res["R_summary"] = {f"{k[0]}/d{k[1]}/c{k[2]}/{k[3]}": {"min": int(v.min()), "q10": float(np.quantile(v, .1)),
                                                       "median": float(np.median(v)), "max": int(v.max())}
                    for k, v in R.items()}

# ---------------------------------------------------------------- eye
EYE_E = {f"{b}/c{st}": max(X.frame_E(decks[b], st, wires, MP).values()) for b, st in FR}
assert EYE_E == {"D9/c1": 4, "D9/c3": 2, "D/c1": 6, "D/c3": 5}
EYE_EQ = {f"{b}/c{st}": X.eq_pattern(decks[b], wires, st) for b, st in FR}
res["eye_E"] = EYE_E

CACHE = {}


def costs(rule, d, st, law, pattern):
    key = (rule, d, st, law, pattern)
    if key not in CACHE:
        a, b = CC[(rule, d, st, law)]
        CACHE[key] = X.fork_costs(a.astype(np.int64), b.astype(np.int64), pattern, A)
    return CACHE[key]


def cell(rule, d, st, law, pattern, E, keep=False):
    m = costs(rule, d, st, law, pattern)
    bnd = X.bound(m, A)
    rep = R[(rule, d, st, law)] <= E
    out = {"joint": float(np.mean(bnd * rep)), "repeat_alone": float(np.mean(rep)), "fork_alone": float(np.mean(bnd)),
           "zero_merge": float(np.mean(m == 0)), "reject": float(np.mean(m < 0)),
           "zero_merge_and_repeat_pass": float(np.mean((m == 0) & rep)),
           "merges_min": int(m[m >= 0].min()) if (m >= 0).any() else None}
    if keep:
        out["merges_hist"] = {int(k): int(v) for k, v in zip(*np.unique(m, return_counts=True))}
        out["_contrib"] = bnd * rep
    return out


def all_cells(E_by, EQ_by, keep=False):
    out = {}
    for rule in Y.RULES:
        for d in Y.DEPTHS:
            for b, st in FR:
                for law in X.LAWS:
                    out[f"{rule}/d{d}/{b}/c{st}/{law}"] = cell(rule, d, st, law, EQ_by[f"{b}/c{st}"], E_by[f"{b}/c{st}"],
                                                               keep)
    return out


eye = all_cells(EYE_E, EYE_EQ, keep=True)
np.savez_compressed(f"{OUT}/contrib_{LANG}.npz", **{k.replace("/", "_"): v.pop("_contrib") for k, v in eye.items()})
res["eye_cells"] = eye
log("eye cells")

# BFS replay on every eye packet; scalar-code replay on NCHK packets per cell
nb = ns = 0
for b, st in FR:
    pat = list(EYE_EQ[f"{b}/c{st}"])
    comps = X.comparisons(st)
    for law in X.LAWS:
        for rule in Y.RULES:
            for d in Y.DEPTHS:
                a, bb = CC[(rule, d, st, law)]
                m = costs(rule, d, st, law, EYE_EQ[f"{b}/c{st}"])
                for k in range(NPK):
                    rej, mm = X.eval_packet_bfs(a[k].tolist(), bb[k].tolist(), pat, A)
                    assert (rej is None) == (m[k] >= 0) and (rej is not None or mm == m[k])
                    nb += 1
                for k in range(min(NCHK, NPK)):
                    pan = [list(map(int, PK[st][law][p][k])) for p in range(9)]
                    sa, sb = Y.scalar_comp_codes(rule, pan, d, A, vow, comps)
                    rej, mm = X.eval_packet(sa, sb, pat, A)
                    assert (rej is None) == (m[k] >= 0) and (rej is not None or mm == m[k])
                    ns += 1
res["bfs_replay_packets"] = nb
res["scalar_code_replay_packets"] = ns
log("replays", nb, ns)

# ---------------------------------------------------------------- null (a): random-head decks (W744 seed 744, first NNULL)
ctl = L.control_decks(NNULL, 744)
nullA = {k: [] for k in eye}
nullA_E = {f"{b}/c{st}": [] for b, st in FR}
for i, rep in enumerate(ctl):
    E_ = {f"{b}/c{st}": max(X.frame_E(rep[b], st, wires, MP).values()) for b, st in FR}
    EQ_ = {f"{b}/c{st}": X.eq_pattern(rep[b], wires, st) for b, st in FR}
    for k, v in E_.items():
        nullA_E[k].append(v)
    for k, v in all_cells(E_, EQ_).items():
        nullA[k].append(v["joint"])
    if i % 25 == 0:
        log("null A", i, len(CACHE))

# ---------------------------------------------------------------- null (b): shuffled glyphs (W744 construction, seed 7443)
rng_s = random.Random(7443)
nullB = {k: [] for k in eye}
nullB_E = {f"{b}/c{st}": [] for b, st in FR}
for i in range(NNULL):
    E_, EQ_ = {}, {}
    for b, st in FR:
        B = decks[b]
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
        nullB_E[f"{b}/c{st}"].append(E_[f"{b}/c{st}"])
    for k, v in all_cells(E_, EQ_).items():
        nullB[k].append(v["joint"])
log("nulls done", len(CACHE))


def summ(v, ev):
    v = np.array(v)
    return {"min": float(v.min()), "median": float(np.median(v)), "max": float(v.max()),
            "frac_le_.001": float(np.mean(v <= .001)), "p_high": (1 + int((v >= ev).sum())) / (1 + len(v))}


res["null_random_decks"] = {k: summ(v, eye[k]["joint"]) for k, v in nullA.items()}
res["null_shuffled_glyphs"] = {k: summ(v, eye[k]["joint"]) for k, v in nullB.items()}
res["null_E"] = {"random_decks": {k: [int(min(v)), float(np.median(v)), int(max(v))] for k, v in nullA_E.items()},
                 "shuffled_glyphs": {k: [int(min(v)), float(np.median(v)), int(max(v))] for k, v in nullB_E.items()}}
# per-language per-replicate max joint over this language's 8 cells of each rule (merged with the other language later)
res["null_rep_max"] = {}
for nm, nd in (("random_decks", nullA), ("shuffled_glyphs", nullB)):
    res["null_rep_max"][nm] = {}
    for rule in Y.RULES:
        for d in Y.DEPTHS:
            ks = [k for k in eye if k.startswith(f"{rule}/d{d}/")]
            res["null_rep_max"][nm][f"{rule}/d{d}"] = [max(nd[k][i] for k in ks) for i in range(NNULL)]

# ---------------------------------------------------------------- plants (true model)
prng = random.Random(7554 if LANG == "EN27" else 7555)
mapnames = [k for k in MP if k != "U"]
codes, alpha = W.book_codes(LANG)
plants = {}
for rule in Y.RULES:
    for d in Y.DEPTHS:
        vals = []
        for i in range(NPLANT):
            law = X.LAWS[i % 2]
            b, st = FR[(i // 2) % 4]
            lengths = W.eye_lengths(wires, st)
            _, pk = X.make_packets(prng, codes, A, lengths, st, 1)
            pan = [list(map(int, pk[law][p][0])) for p in range(9)]
            tab = X.Table(prng, A)
            name = prng.choice(mapnames)
            wr, zs, ins = Y.encrypt_packet(rule, pan, d, A, vow, tab, MP[name][0], decks[b], st)
            Ep = max(X.frame_E(decks[b], st, wr, MP).values())
            Rt = Y.triple_repeats_scalar(ins)
            assert Rt <= Ep
            pat = X.eq_pattern(decks[b], wr, st)
            s = cell(rule, d, st, law, pat, Ep)
            vals.append({"law": law, "frame": f"{b}/c{st}", "mask": name, "E": Ep, "R_true": Rt,
                         **{kk: s[kk] for kk in ("joint", "repeat_alone", "fork_alone", "zero_merge", "reject")}})
        plants[f"{rule}/d{d}"] = vals
    log("plants", rule)
res["plants"] = plants
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/run_{LANG}.json", "w"), indent=1)
log("done")
