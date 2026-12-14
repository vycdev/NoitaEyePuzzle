"""W735 qualification: masks, counters, planted encodings (no eye glyph is read here except c0/header constants)."""
import json
import random
import sys
import time

import numpy as np
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import w735lib as W
L = W.L

OUT = sys.argv[1] if len(sys.argv) > 1 else "out"
NMAX = 137
res = {}
t0 = time.time()

# 1. masks --------------------------------------------------------------------------------------------
mchk = {}
for sname, stop in W.STOPS:
    a = W.shuffles(stop, NMAX)
    b = W.shuffles_independent(stop, NMAX)
    ref = np.array(L.rows(stop, 31))
    mchk[sname] = {"independent_equal": bool((a == b).all()), "w720_rows_equal_first31": bool((a[:31] == ref).all()),
                   "all_perms": bool(all(sorted(r) == list(range(82)) for r in a))}
    assert mchk[sname]["independent_equal"] and mchk[sname]["w720_rows_equal_first31"] and mchk[sname]["all_perms"]
mp = W.all_maps(NMAX)
for name, (F, Fi) in mp.items():
    for t in range(NMAX):
        assert (Fi[t][F[t]] == np.arange(82)).all(), name
# cumulative check by explicit composition at a few clocks
Q = W.shuffles(W.L.STOP82, NMAX)
for t in (0, 1, 5, 50, 136):
    z = np.arange(82)
    y = z.copy()
    for k in range(t + 1):
        y = Q[k][y]
    assert (mp["s82/C"][0][t] == y).all()
res["masks"] = mchk
decks = L.decks()
res["decks"] = {k: list(v) for k, v in decks.items()}

# 2. counters ------------------------------------------------------------------------------------------
rng = random.Random(7350)
cchk = 0
for trial in range(60):
    lens = [rng.randint(5, 60) for _ in range(9)]
    base = rng.choice([2, 3, 5, 82])
    k = rng.randint(1, 5)
    seqs = [[rng.randrange(base) for _ in range(n)] for n in lens]
    # replicate as batch of 1 per panel
    ind = W.pair_counts([np.array([s]) for s in seqs], k, base)[0]
    dirc = W.pair_count_direct(seqs, k)
    ps = len(W.pair_set(seqs, k))
    assert ind == dirc == ps, (ind, dirc, ps)
    cchk += 1
# batch independence: rows counted separately
seqA = [[rng.randrange(3) for _ in range(30)] for _ in range(9)]
seqB = [[rng.randrange(3) for _ in range(30)] for _ in range(9)]
batch = W.pair_counts([np.array([a, b]) for a, b in zip(seqA, seqB)], 3, 3)
assert batch[0] == W.pair_count_direct(seqA, 3) and batch[1] == W.pair_count_direct(seqB, 3)
res["counter_checks"] = cchk + 1

# 3. plants --------------------------------------------------------------------------------------------
wires = L.load_wires()
C0 = [w[0] for w in wires]


def random_table(rng, A, d):
    tab = {}

    def T(ctx, x):
        if ctx not in tab:
            tab[ctx] = rng.sample(range(82), A)
        return tab[ctx][x]
    return T


def encode_packet(texts, d, T, F, B, start):
    """texts: list of 9 letter-code lists. Returns wires, zs, ys."""
    out_w, out_z, out_y = [], [], []
    fp = W.first_prev(B, start)
    for p, x in enumerate(texts):
        z = []
        for t in range(len(x)):
            ctx = tuple(x[t - j] if t - j >= 0 else -1 for j in range(d, 0, -1))
            z.append(T(ctx, x[t]))
        y = [int(F[t][z[t]]) for t in range(len(z))]
        g = W.sd_encode(B, y, fp)
        head = [C0[p]] + ([66, 5] if start == 3 else [])
        out_w.append(head + g)
        out_z.append(z)
        out_y.append(y)
    return out_w, out_z, out_y


prng = random.Random(7351)
plants = {"n": 0, "E_ge_R": 0, "forced_subset": 0, "trace_exact": 0, "direct_checked": 0,
          "min_margin": None, "slides_U": 0, "forced_pairs_total": 0, "rows": []}
boundary = None
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    for (bname, start) in W.FRAMES:
        B = decks[bname]
        lengths = W.eye_lengths(wires, start)
        for mname, (F, Fi) in mp.items():
            for d in range(6):
                for law in ("L1", "L2", "L3"):
                    offs = W.sample_offsets(prng, len(codes), lengths, 1)
                    panels = W.build_law(codes, offs, lengths, start, law, d)
                    texts = [list(map(int, pnl[0])) for pnl in panels]
                    T = random_table(prng, A, d)
                    wr, zs, ys = encode_packet(texts, d, T, F, B, start)
                    # decoder side: SD trace and unmask from the wires only
                    zrec = []
                    for p in range(9):
                        y2 = W.sd_trace(B, wr[p][start:], W.first_prev(B, start))
                        assert y2 == ys[p]
                        zrec.append(list(map(int, W.unmask(y2, Fi))))
                    assert zrec == zs
                    plants["trace_exact"] += 1
                    R = int(W.pair_counts([np.array([s]) for s in texts], d + 3, A)[0])
                    Eset = W.pair_set(zrec, 3)
                    E = len(Eset)
                    Ebatch = int(W.pair_counts([np.array([s]) for s in zrec], 3, 82)[0])
                    assert E == Ebatch
                    forced = {((p, t + d), (q, u + d)) for (p, t), (q, u) in W.pair_set(texts, d + 3)}
                    assert len(forced) == R
                    sub = forced <= Eset
                    plants["n"] += 1
                    plants["E_ge_R"] += int(E >= R)
                    plants["forced_subset"] += int(sub)
                    plants["forced_pairs_total"] += R
                    mg = E - R
                    plants["min_margin"] = mg if plants["min_margin"] is None else min(plants["min_margin"], mg)
                    if plants["direct_checked"] < 40 and d >= 3:
                        assert W.pair_count_direct(zrec, 3) == E
                        assert W.pair_count_direct(texts, d + 3) == R
                        plants["direct_checked"] += 1
                    if mname == "U":
                        for (p, t), (q, u) in forced:
                            gp = wr[p][start + t:start + t + 3]
                            gq = wr[q][start + u:start + u + 3]
                            if gp != gq:
                                plants["slides_U"] += 1
                                if boundary is None and gp[1:] == gq[1:]:
                                    prevp, prevq = wr[p][start + t - 1], wr[q][start + u - 1]
                                    pos = {c: i for i, c in enumerate(B)}
                                    boundary = {"lang": lang, "deck": bname, "start": start, "d": d,
                                                "pair": [[W.PANELS[p], t], [W.PANELS[q], u]],
                                                "ranks": zrec[p][t:t + 3], "glyphs": [gp, gq],
                                                "preceding_glyphs": [prevp, prevq],
                                                "B_slots_preceding": [pos[prevp], pos[prevq]],
                                                "B_slots_first_glyphs": [pos[gp[0]], pos[gq[0]]]}
                    plants["rows"].append([lang, bname, start, mname, d, law, R, E])
assert plants["E_ge_R"] == plants["n"] == plants["forced_subset"]
res["plants"] = {k: v for k, v in plants.items() if k != "rows"}
res["boundary_example"] = boundary

# 3b. adversarial texts: overlapping repeats, repeated word with unequal predecessors ---------------------
adv = []
for lang in L.LANGS:
    codes, alpha = W.book_codes(lang)
    A = len(alpha)
    ix = {c: i for i, c in enumerate(alpha)}
    for (bname, start) in W.FRAMES:
        B = decks[bname]
        lengths = W.eye_lengths(wires, start)
        base_off = W.sample_offsets(prng, len(codes), lengths, 1)
        texts = [list(map(int, codes[base_off[0, p]:base_off[0, p] + lengths[p]])) for p in range(9)]
        word = "SAMPO " if lang == "EN27" else "SAMPO "
        mk = {
            0: ("A" * lengths[0]),
            1: ("AB" * 80)[:lengths[1]],
            2: "".join(c + word for c in "XYZQWERTYUIOPLKJHGFDSAMNBVCX" * 5)[:lengths[2]],
            3: ("ABA" * 60)[:lengths[3]],
        }
        for p, s in mk.items():
            texts[p] = [ix[c] for c in s]
        for mname, (F, Fi) in mp.items():
            for d in range(6):
                T = random_table(prng, A, d)
                wr, zs, ys = encode_packet(texts, d, T, F, B, start)
                zrec = [list(map(int, W.unmask(W.sd_trace(B, wr[p][start:], W.first_prev(B, start)), Fi)))
                        for p in range(9)]
                assert zrec == zs
                assert all(a != b for w in wr for a, b in zip(w[1:], w[2:]))  # c0 stays outside
                R = int(W.pair_counts([np.array([s]) for s in texts], d + 3, A)[0])
                Eset = W.pair_set(zrec, 3)
                forced = {((p, t + d), (q, u + d)) for (p, t), (q, u) in W.pair_set(texts, d + 3)}
                assert forced <= Eset and len(Eset) >= R
                adv.append([lang, bname, start, mname, d, R, len(Eset)])
res["adversarial"] = {"n": len(adv), "all_pass": True, "min_R": min(r[5] for r in adv),
                      "max_R": max(r[5] for r in adv)}
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/qual.json", "w"), indent=1)
json.dump(plants["rows"], open(f"{OUT}/qual_plants_rows.json", "w"))
print(json.dumps({k: v for k, v in res.items() if k != "decks"}, indent=1))
