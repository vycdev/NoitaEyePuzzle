"""W763 checks before the eye run counts. Usage: python -I qual.py OUT"""
import json
import os
import random
import sys
import time
from itertools import product

import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w763lib as V  # noqa: E402
W, L = V.W, V.L

OUT = sys.argv[1]
os.makedirs(OUT, exist_ok=True)
t0 = time.time()
res = {}
wires = L.load_wires()
decks = L.decks()
MP = W.all_maps(140)
assert len(MP) == 13

# 1. fork masks as fixed in the note
FIX = {"E1": [25, 26, 27, 28, 33, 34, 35, 36],
       ("E4", "D"): [21, 22, 23, 24, 28], ("E4", "D9"): [21, 22, 23, 24, 25, 28],
       ("E4x", "D"): [21, 22, 23, 24, 28, 32, 33, 34, 36, 37],
       ("E4x", "D9"): [21, 22, 23, 24, 25, 28, 32, 33, 34, 36, 37, 38]}
for b, st in V.FRAMES:
    ys = V.ranks(decks[b], wires, st)
    assert V.opening_ok(ys, st)
    assert V.fork_mask(ys, "E1", st) == tuple(c - st for c in FIX["E1"])
    for s in ("E4", "E4x"):
        assert V.fork_mask(ys, s, st) == tuple(c - st for c in FIX[(s, b)])
res["fork_masks"] = "as fixed in the note"

# 2. stage 1: index vs direct vocabulary scan
rng = random.Random(76301)
BOOKS = {lang: V.Book(lang) for lang in L.LANGS}
n2 = 0
for lang, bk in BOOKS.items():
    el = bk.eligible(49)
    for st in (1, 3):
        for side, K in (("E1", FIX["E1"]), ("E4", FIX[("E4", "D9")]), ("E4x", FIX[("E4x", "D")])):
            Kp = tuple(c - st for c in K)
            for _ in range(400):
                o = int(el[rng.randrange(len(el))])
                a = V.stage1(bk, o, Kp)
                b = V.stage1(bk, o, Kp, direct=True)
                assert a[0] == b[0] and (a[1] is None or [r[3] for r in a[1]] == [r[3] for r in b[1]]), (lang, o)
                n2 += 1
            for _ in range(200):  # random masks
                m = sorted(rng.sample(range(0, 40), rng.randrange(1, 6)))
                o = int(el[rng.randrange(len(el))])
                a = V.stage1(bk, o, tuple(m))
                b = V.stage1(bk, o, tuple(m), direct=True)
                assert a[0] == b[0] and (a[1] is None or [r[3] for r in a[1]] == [r[3] for r in b[1]])
                n2 += 1
res["stage1_index_vs_direct"] = n2
print("stage1 index", n2, time.time() - t0, flush=True)

# 3. tiny complete stage 1 by brute force over all letters at the mask positions
ntiny = 0
for lang in L.LANGS:
    alpha = L.ALPHA[lang]
    letters = "AEKLSTOI" if lang == "EN27" else "AEKLSTÄY"
    for rep in range(60):
        words = ["".join(rng.choice(letters) for _ in range(rng.randrange(1, 5))) for _ in range(12)]
        text = " ".join(rng.choice(words) for _ in range(40))
        bk = V.Book(lang, text=text)
        vocab = set(bk.vocab)
        for _ in range(10):
            o = int(bk.starts[rng.randrange(len(bk.starts))])
            if o + 8 > len(text):
                continue
            K = tuple(sorted(rng.sample(range(8), rng.randrange(1, 4))))
            st, toks = V.stage1(bk, o, K)
            # brute force
            if any(text[o + k] == " " for k in K):
                assert st == "space"
                ntiny += 1
                continue
            cnt = 0
            for combo in product(alpha[:-1], repeat=len(K)):
                t2 = list(text)
                ok = True
                for k, ch in zip(K, combo):
                    p = o + k
                    if ch == text[p] or (ch in bk.vow) != (text[p] in bk.vow):
                        ok = False
                        break
                    t2[p] = ch
                if not ok:
                    continue
                t2 = "".join(t2)
                # every touched token must be in the vocabulary
                for k in K:
                    p = o + k
                    s0, e0 = int(bk.ts[p]), int(bk.te[p])
                    if t2[s0:e0] not in vocab:
                        ok = False
                        break
                cnt += ok
            n = 0 if st != "ok" else int(np.prod([len(r[3]) for r in toks]))
            assert n == cnt, (lang, rep, o, K, n, cnt)
            ntiny += 1
res["stage1_tiny_bruteforce"] = ntiny
print("tiny", ntiny, flush=True)

# 4. consistency: dictionaries vs sorting
nc = 0
for _ in range(3000):
    e = [(rng.randrange(3), rng.randrange(4), rng.randrange(4)) for _ in range(rng.randrange(1, 8))]
    assert V.consistent_set(e) == V.consistent_sorted(e)
    nc += 1
res["consistency_dict_vs_sort"] = nc

# 5. bitset join vs direct pairwise
nj = 0
for _ in range(200):
    left = [{(rng.randrange(3), rng.randrange(5), rng.randrange(5)) for _ in range(3)} for _ in range(15)]
    right = [{(rng.randrange(3), rng.randrange(5), rng.randrange(5)) for _ in range(3)} for _ in range(15)]
    left = [s for s in left if V.consistent_set(s)]
    right = [s for s in right if V.consistent_set(s)]
    a = sorted(V.bitset_join(left, right))
    b = sorted((i, j) for i in range(len(left)) for j in range(len(right)) if V.direct_pair_ok(left[i], right[j]))
    assert a == b
    nj += 1
res["join_bitset_vs_direct"] = nj

# 6. count_tokens vs brute force (cross-token equal rows)
nt = 0
for _ in range(500):
    toks = []
    for _ in range(rng.randrange(1, 4)):
        k = rng.randrange(1, 3)
        rows = [rng.randrange(2) for _ in range(k)]
        zz = [rng.randrange(3) for _ in range(k)]
        cands = [tuple(rng.randrange(4) for _ in range(k)) for _ in range(rng.randrange(1, 4))]
        # keep only internally consistent candidates (as filter_cands does)
        cands = [c for c in cands if all((zz[i] == zz[j]) == (c[i] == c[j]) for i in range(k) for j in range(i + 1, k)
                                         if rows[i] == rows[j])]
        toks.append((rows, zz, cands))
    n, cp, first = V.count_tokens(toks)
    m = 0
    for combo in product(*[t[2] for t in toks]):
        ent = [(r, c, z) for (rows, zz, _), cc in zip(toks, combo) for r, c, z in zip(rows, cc, zz)]
        m += V.consistent_sorted(ent)
    assert n == m, (n, m)
    nt += 1
res["count_tokens_bruteforce"] = nt
print("units ok", time.time() - t0, flush=True)


# 7. full-size forward plants
class Table:
    def __init__(self, rng, A):
        self.rng, self.A, self.rows = rng, A, {}

    def __call__(self, h, x):
        if h not in self.rows:
            self.rows[h] = self.rng.sample(range(82), self.A)
        return self.rows[h][x]


def pick_sub(bk, o, Lc, rng, cross=False, multi=False, avoid=(), lo=0):
    """Choose one touched token inside [o, o+Lc) (or crossing the cutoff if cross) and a real-word class-preserving
    replacement; returns dict book position -> new letter."""
    t = bk.text
    toks = sorted({int(bk.ts[p]) for p in range(o, o + Lc) if t[p] != " "})
    rng.shuffle(toks)
    for s0 in toks:
        e0 = int(bk.te[s0])
        if s0 in avoid:
            continue
        if cross != (e0 > o + Lc):
            continue
        w = t[s0:e0]
        cl = [c in bk.vow for c in w]
        cands = []
        for v in bk.bylen.get(len(w), ()):
            if v == w or [c in bk.vow for c in v] != cl:
                continue
            diff = [i for i in range(len(w)) if v[i] != w[i]]
            if any(s0 + i >= o + Lc or s0 + i < o + lo for i in diff):
                continue
            if multi and len(diff) < 2:
                continue
            cands.append((v, diff))
        if cands:
            v, diff = rng.choice(cands)
            return {s0 + i: v[i] for i in diff}, s0
    return None, None


def plant(bk, lang, B, start, mname, rng, kind):
    A = bk.A
    lens = [len(w) - start for w in wires]
    el = bk.eligible(max(lens) + 5)
    alpha = bk.alpha
    for _ in range(200):
        o1 = int(el[rng.randrange(len(el))])
        o4 = o1 if kind == "conflict" else int(el[rng.randrange(len(el))])
        L1, L4 = 49 - start + 1, 31 - start + 1
        s1, a1 = pick_sub(bk, o1, L1, rng, multi=(kind == "multi"), lo=25 - start)
        if s1 is None:
            continue
        s1b, _ = pick_sub(bk, o1, L1, rng, avoid=(a1,), lo=25 - start)
        if s1b:
            s1.update(s1b)
        s4, _ = pick_sub(bk, o4, L4, rng, cross=(kind == "cross"), lo=21 - start)
        if s4 is None:
            continue
        break
    else:
        return None
    txt = bk.text
    seg = lambda o, n: [alpha.index(c) for c in txt[o:o + n]]  # noqa: E731
    texts = [None] * 9
    texts[0] = seg(o1, lens[0])
    w1 = list(txt[o1:o1 + lens[1]])
    for p, ch in s1.items():
        w1[p - o1] = ch
    texts[1] = [alpha.index(c) for c in w1]
    texts[6] = seg(o4, lens[6])
    e5 = list(txt[o4:o4 + lens[8]])
    for p, ch in s4.items():
        e5[p - o4] = ch
    texts[8] = [alpha.index(c) for c in e5]
    for p in (2, 3, 4, 5, 7):
        texts[p] = seg(int(el[rng.randrange(len(el))]), lens[p])
    texts[2][:24 - start + 1] = texts[0][:24 - start + 1]
    texts[7][:20 - start + 1] = texts[6][:20 - start + 1]
    T1 = Table(rng, A)
    F, Fi = MP[mname]
    vow = {alpha.index(c) for c in bk.vow}
    real = wires
    out = []
    conflict_entry = None
    T2 = None
    if kind == "conflict":
        h0 = V.row_codes([V.cls_of(c, A, vow) for c in texts[6]])[0]
        x0 = texts[6][0]
        T1(h0, x0)
        row = list(T1.rows[h0])
        other = (x0 + 1) % (A - 1)
        row2 = list(row)
        row2[x0], row2[other] = row[other], row[x0]
        T2rows = dict(T1.rows)
        T2rows[h0] = row2
        conflict_entry = (h0, x0)

        def T2(h, x):
            if h not in T2rows:
                T2rows[h] = T1(h, 0) is not None and T1.rows[h]
            return T2rows[h][x]
    fp = W.first_prev(B, start)
    for p in range(9):
        hs = V.row_codes([V.cls_of(c, A, vow) for c in texts[p]])
        tab = T2 if (T2 is not None and p in (6, 7, 8)) else T1
        ys = [int(F[t][tab(h, x)]) for t, (h, x) in enumerate(zip(hs, texts[p]))]
        out.append(list(real[p][:start]) + W.sd_encode(B, ys, fp))
    return out, o1, o4, s1, s4, conflict_entry


nplant = 0
plants_log = []
for lang, bk in BOOKS.items():
    el1 = bk.eligible(49)
    for b, st in V.FRAMES:
        B = decks[b]
        for kind in ("multi", "cross", "conflict"):
            mname = list(MP)[rng.randrange(12)]
            pl = plant(bk, lang, B, st, mname, rng, kind)
            assert pl is not None, (lang, b, st, kind)
            pw, o1, o4, s1, s4, ce = pl
            ys = V.ranks(B, pw, st)
            assert V.opening_ok(ys, st)
            masks = {s: V.fork_mask(ys, s, st) for s in V.SIDES}
            assert sorted(masks["E1"]) == sorted(p - o1 for p in s1), (masks["E1"], s1)
            assert sorted(masks["E4"]) == sorted(p - o4 for p in s4)
            if kind == "multi":
                assert any(len([p for p in s1 if bk.ts[p] == t0_]) >= 2 for t0_ in {int(bk.ts[p]) for p in s1})
            if kind == "cross":
                assert any(int(bk.te[p]) > o4 + 31 - st + 1 for p in s4)
            others = [int(el1[rng.randrange(len(el1))]) for _ in range(30)]
            offs = {"E1": [o1] + others, "E4": [o4] + others, "E4x": [o4] + others}
            eng = V.Engine(bk, st)
            r = eng.run(masks, ys, {mname: MP[mname]}, offs, check=True, keep=True)
            mr = r["maps"][mname]
            k4 = [(a, c) for a, c, *_ in mr["kept_E4"]]
            k4x = [(a, c) for a, c, *_ in mr["kept_E4x"]]
            assert r["stage1"]["E1"]["ok"] >= 1 and r["stage1"]["E4"]["ok"] >= 1
            if kind == "conflict":
                # each pair consistent alone, the join rejects the planted pair
                ex_ok1 = any(e for e in [1] if mr["E1"]["offsets"] >= 1)
                assert ex_ok1 and mr["E4"]["offsets"] >= 1
                assert (o1, o4) not in k4, "conflict plant not rejected"
                # but the pair survives if E4 is checked with its own table (sanity: each side alone)
            else:
                assert (o1, o4) in k4, (lang, b, st, kind, "planted pair lost")
                assert (o1, o4) in k4x, (lang, b, st, kind, "planted pair lost in extended tier")
            plants_log.append({"lang": lang, "frame": f"{b}/c{st}", "kind": kind, "map": mname,
                               "E1_mask": list(masks["E1"]), "E4_mask": list(masks["E4"]),
                               "stage1": r["stage1"], "join_pairs": mr["join_E4"]["pairs"], "checks": r["checks"]})
            nplant += 1
res["plants"] = plants_log
res["n_plants"] = nplant
res["seconds"] = round(time.time() - t0, 1)
json.dump(res, open(f"{OUT}/qual.json", "w"), indent=1)
print("ALL CHECKS PASSED", nplant, "plants", res["seconds"], "s")
