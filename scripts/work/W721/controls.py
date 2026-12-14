"""W721 qualification: exhaustive tiny composite-modulus checks and planted EN27/FI30 encodings."""
import itertools
import json
import os
import random
import sys
import time
import unicodedata

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import w721lib as w

OUT = w.OUTDIR + "/"


# ------------------------------------------------------------------ tiny exhaustive
def brute_minL(ys, pairs, m, Lmax, kmode):
    nclk = max(max(len(y) for y in ys), 1)
    clocks = sorted({c for (a, c), (b, d) in pairs} | {d for (a, c), (b, d) in pairs})
    for L in range(Lmax + 1):
        for h in itertools.product(range(m), repeat=L):
            ks = itertools.product(range(m), repeat=len(clocks)) if kmode == "clock" else [None]
            for kv in ks:
                kk = dict(zip(clocks, kv)) if kv is not None else None

                def x(p, t):
                    v = ys[p][t]
                    for j in range(1, L + 1):
                        if t - j >= 0:
                            v += h[j - 1] * ys[p][t - j]
                    if kk is not None:
                        v += kk[t]
                    return v % m

                if all(x(a, c) == x(b, d) for (a, c), (b, d) in pairs):
                    return L
    return None


def tiny(n_cases=400, seed=7211):
    rng = random.Random(seed)
    agree = 0
    explicit_agree = 0
    stats = {"none": 0, "found": 0}
    fails = [None, None, None]
    for case in range(n_cases):
        m = rng.choice([6, 10])
        primes = (2, 3) if m == 6 else (2, 5)
        ys = [[rng.randrange(m) for _ in range(4)] for _ in range(3)]
        kmode = rng.choice(["const", "clock"])
        npairs = rng.randint(1, 4)
        pairs = []
        for _ in range(npairs):
            a, b = rng.sample(range(3), 2)
            ca = rng.randrange(1, 4)
            cb = ca if rng.random() < 0.3 else rng.randrange(1, 4)
            pairs.append(((a, ca), (b, cb)))
        if kmode == "clock" and len({c for p in pairs for (_, c) in p}) > 3:
            kmode = "const"
        Lcap = 2
        bL = brute_minL(ys, pairs, m, Lcap, kmode)
        A, b, info = w.system(pairs, 0, ys, fails, kmode, Lcap)
        Ls = []
        for p in primes:
            L, _ = w.min_L(A, b, p)
            Ls.append(L)
        sL = None if any(L is None for L in Ls) else max(Ls)
        if sL == bL:
            agree += 1
        else:
            print("TINY MISMATCH", case, m, kmode, pairs, ys, bL, sL)
        stats["none" if bL is None else "found"] += 1
        # explicit clock columns route at every L
        ok = True
        for L in range(Lcap + 1):
            ex = all(w.consistent_explicit(pairs, 0, ys, fails, kmode, L, p) for p in primes)
            el = all(w.rank_at(A, b, p, L)[1] for p in primes)
            if ex != el or ex != (bL is not None and bL <= L):
                ok = False
        explicit_agree += ok
    # deliberately inconsistent cycle: three panels, triangle of clocks with mismatching sums
    ys = [[1, 2, 3, 4], [2, 3, 4, 5], [7, 1, 1, 1]]
    pairs = [((0, 1), (1, 2)), ((1, 2), (2, 3)), ((2, 3), (0, 1))]  # same class -> triangle collapses to 2 edges
    A, b, info = w.system(pairs, 0, ys, fails, "clock", 2)
    return {"cases": n_cases, "brute_vs_solver_agree": agree, "explicit_route_agree_all_L": explicit_agree, **stats}


def cycle_control():
    """Two separate copy classes whose clock edges form a closed path with nonzero net difference at L=0."""
    fails = [None, None]
    ys = [[5, 9, 2, 7, 1], [3, 4, 6, 1, 8]]
    # class1: (0,1)~(1,2): k1-k2 = y1[2]-y0[1] ; class2: (0,2)~(1,1): k2-k1 = y1[1]-y0[2]
    pairs = [((0, 1), (1, 2)), ((0, 2), (1, 1))]
    A, b, info = w.system(pairs, 0, ys, fails, "clock", 0)
    net = (ys[1][2] - ys[0][1]) + (ys[1][1] - ys[0][2])
    res = {"cycle_rows": info["cycle_rows"], "net": net}
    for p in (2, 41):
        L, _ = w.min_L(A, b, p)
        res["consistent_L0_mod%d" % p] = L == 0
        res["expected_mod%d" % p] = net % p == 0
    return res


# ------------------------------------------------------------------ planted
def norm_text(path, letters):
    s = unicodedata.normalize("NFC", open(path, encoding="utf-8").read()).upper()
    out = []
    sp = True
    for ch in s:
        if ch in letters:
            out.append(ch)
            sp = False
        elif not sp:
            out.append(" ")
            sp = True
    return "".join(out)


EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
OPEN_GROUPS = [(list(range(9)), 2), ([0, 1, 2], 24), ([3, 4, 5, 6, 7, 8], 5), ([4, 6, 7, 8], 9), ([6, 7, 8], 20)]


def planted_plain(text, lengths, pairs, rng):
    uf = w.UF()
    for grp, n in OPEN_GROUPS:
        for c in range(1, n + 1):
            for g in grp[1:]:
                uf.union((grp[0], c), (g, c))
    for a, b in pairs:
        uf.union(a, b)
    base = []
    for ln in lengths:
        o = rng.randrange(len(text) - ln - 1)
        base.append(text[o:o + ln])
    plain = []
    for pn, ln in enumerate(lengths):
        row = []
        for c in range(ln):
            r = uf.find((pn, c)) if c >= 1 else (pn, c)
            row.append(base[r[0]][r[1]])
        plain.append(row)
    return plain


def encrypt_panels(plain, alphabet, B, rule, h, kvec, xmap, eye_msgs):
    kind, frame = rule
    start = w.start_of(kind, frame)
    msgs, ys_all = [], []
    for pn, row in enumerate(plain):
        head = [eye_msgs[pn][0]] + ([66, 5] if start == 3 else [])
        xs = [xmap[alphabet.index(ch)] for ch in row[start:]]
        ys = []
        for t, x in enumerate(xs):
            v = x - kvec[t]
            for j in range(1, len(h) + 1):
                if t - j >= 0:
                    v -= h[j - 1] * ys[t - j]
            ys.append(v % 82)
        if kind == "SD":
            msg = w.enc_sd(B, ys, start, head)
        else:
            msg = w.enc_machine(B, ys, frame, head)
        msgs.append(msg)
        ys_all.append(ys)
    return msgs, ys_all


def shuffled_pairs(pairs, lengths, start, rng):
    win = w.windows_of(pairs)
    while True:
        sh = {}
        for bd, cs in win.items():
            lo, hi = min(cs), max(cs)
            sh[bd] = rng.randint(start - lo, lengths[bd] - 1 - hi)
        if len(set(sh.values())) > 1:
            break
    return [((a, ca + sh[a]), (b, cb + sh[b])) for (a, ca), (b, cb) in pairs]


def chance_log10(A, b, L):
    tot = 0.0
    out = {}
    for p in w.PRIMES:
        rk, ok = w.rank_at(A, b, p, L)
        c = w.checks_at(A, b, p, L, rk)
        out[p] = c
        tot += c * np.log10(p)
    return -tot, out


def planted(seed=721):
    rng = random.Random(seed)
    eye = w.load_messages()
    lengths = [len(m) for m in eye]
    texts = {"EN": (norm_text(w.KAL_EN, EN), EN), "FI": (norm_text(w.KAL_FI, FI), FI)}
    atl = w.atlas_pairs()
    H = w.hypotheses(atl)
    hyps = ["R13+R4", "P01-05", "P09-17", "P06-17+R", "P11"]
    B = w.decks()["D"]
    rows = []
    bad = 0
    t0 = time.time()
    for rule in w.YRULES:
        kind, frame = rule
        start = w.start_of(kind, frame)
        Lcap = max(lengths) - start - 1
        for lang in ("EN", "FI"):
            text, alph = texts[lang]
            for Lt in (1, 3, 8):
                for kmode in ("const", "clock"):
                    for hy in hyps:
                        pairs = H[hy]
                        plain = planted_plain(text, lengths, pairs, rng)
                        xmap = rng.sample(range(82), len(alph))
                        h = [rng.randrange(82) for _ in range(Lt - 1)] + [rng.randrange(1, 82)]
                        if kmode == "const":
                            kvec = [rng.randrange(82)] * 140
                        else:
                            kvec = [rng.randrange(82) for _ in range(140)]
                        msgs, ys_true = encrypt_panels(plain, alph, B, rule, h, kvec, xmap, eye)
                        ys, fails = w.y_streams(B, msgs, rule)
                        assert ys == ys_true and all(f is None for f in fails)
                        # no doubles, common openings reproduced
                        assert all(m[i] != m[i + 1] for m in msgs for i in range(1, len(m) - 1))
                        r = w.solve_cell(pairs, start, ys, fails, kmode, Lcap)
                        L = r["minL"]
                        sound = L is not None and L <= Lt
                        if not sound:
                            bad += 1
                            print("PLANTED SOUNDNESS FAIL", rule, lang, Lt, kmode, hy, L)
                        lc, ch = chance_log10(r["_A"], r["_b"], L) if L is not None else (None, None)
                        shuf = []
                        for _ in range(5):
                            sp = shuffled_pairs(pairs, lengths, start, rng)
                            rs = w.solve_cell(sp, start, ys, fails, kmode, Lcap)
                            shuf.append(rs.get("minL") if rs["status"] == "ok" else rs["status"])
                        rows.append(dict(rule="%s/%s" % rule, lang=lang, Ltrue=Lt, kmode=kmode, hyp=hy, minL=L,
                                         rows=r["rows"], chance_log10=lc, checks=ch, sound=sound,
                                         shuffled_minL=shuf))
    return rows, bad, time.time() - t0


if __name__ == "__main__":
    os.makedirs(OUT, exist_ok=True)
    t0 = time.time()
    tz = tiny()
    cy = cycle_control()
    print("tiny", tz, "cycle", cy, round(time.time() - t0, 1), "s")
    rows, bad, el = planted()
    print("planted cases", len(rows), "soundness failures", bad, "elapsed", round(el, 1))
    json.dump({"tiny": tz, "cycle": cy, "planted": rows, "planted_soundness_failures": bad}, open(OUT + "controls.json", "w"),
              indent=0, default=str)
