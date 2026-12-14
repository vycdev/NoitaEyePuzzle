"""W677: exhaustive exact-order and any-order counts of Park-Miller deals for a fixed variant menu.

Counts, over all 2,147,483,646 nonzero start states, how many states deal the first k target cards
(k = 1..9) into the first-dealt slots, for each variant in TEST_FIXED.md, for the Eye tuple and 100
random null tuples (numpy default_rng(677)). Standard library + numpy only.

Usage: python -I w677_menu.py OUTDIR
"""
import json
import sys
import time

import numpy as np

P = 2**31 - 1
HALF = P // 2
F32P = np.float32(P)  # = 2^31 in float32
EYE = (50, 80, 36, 76, 63, 34, 27, 77, 33)  # E1, W1, E2, W2, E3, W3, E4, W4, E5
EW_ORDER = (50, 36, 63, 27, 33, 80, 76, 34, 77)  # E1..E5 then W1..W4
SEED = 234899046


# ---------------------------------------------------------------- pick functions (vectorised, int64 in/out)
def pk_T(n, s):  # floor((n+1) s / p): Noita Random(0, n)
    return ((n + 1) * s) // P


def pk_Td(n, s):  # NollaPrng double: (int)((double)(n+1) * (s / 2147483647.0))
    return (np.float64(n + 1) * (s.astype(np.float64) / 2147483647.0)).astype(np.int64)


def pk_Tc(n, s):  # CUDA port: (int)(((double)(n+1) * (double)s) * 4.656612875e-10)
    return ((np.float64(n + 1) * s.astype(np.float64)) * 4.656612875e-10).astype(np.int64)


def pk_Tf(n, s):  # float32 Next() and float32 product
    u = s.astype(np.float32) / F32P
    return (np.float32(n + 1) * u).astype(np.int64)


def pk_R(n, s):  # round(n s / p), the brief
    return (n * s + HALF) // P


def pk_Rf(n, s):  # the brief's f32 check: int(c_float(n * u32 + 0.5))
    u = (s.astype(np.float32) / F32P).astype(np.float64)
    return (n * u + 0.5).astype(np.float32).astype(np.int64)


def pk_S(n, s):  # floor(n s / p): Random(0, n-1), Sattolo idiom
    return (n * s) // P


def pk_S1(n, s):  # 1 + floor(n s / p): Random(1, n) used 0-based
    return 1 + (n * s) // P


def pk_Trev(n, s):  # n - floor((n+1) s / p): deal from the other end
    return n - ((n + 1) * s) // P


PICKS = dict(T=pk_T, Td=pk_Td, Tc=pk_Tc, Tf=pk_Tf, R=pk_R, Rf=pk_Rf, S=pk_S, S1=pk_S1, Trev=pk_Trev)


def interval_table(pick, n, A_unused=None):
    """For pick(n, s), s in [1, P-1]: first state with pick >= t for t = 0..n+2 (bisection; pick is monotone)."""
    t = np.arange(0, n + 3, dtype=np.int64)
    lo = np.ones_like(t)
    hi = np.full_like(t, P)  # exclusive
    for _ in range(33):
        mid = (lo + hi) // 2
        ok = pick(n, np.minimum(mid, P - 1)) >= t
        ok &= mid <= P - 1
        hi = np.where(ok & (lo < hi), mid, hi)
        lo = np.where(~ok & (lo < hi), mid + 1, lo)
    return lo  # first[t]; states with pick == j are [first[j], first[j+1]-1]


_ITAB = {}


def interval(pickname, n, j):
    key = (pickname, n)
    if key not in _ITAB:
        _ITAB[key] = interval_table(PICKS[pickname], n)
    f = _ITAB[key]
    if j < 0 or j > n + 1:
        return 1, 0
    return int(f[j]), int(f[j + 1]) - 1


def ceil_div(a, b):
    return -((-a) // b)


def two_step(l1, r1, l2, r2, A):
    """All x in [l1,r1] with (A x mod P) in [l2,r2], as an int64 array (exact)."""
    if l1 > r1 or l2 > r2:
        return np.zeros(0, dtype=np.int64)
    qmin = ceil_div(A * l1 - r2, P)
    qmax = (A * r1 - l2) // P
    parts = []
    for q in range(qmin, qmax + 1):
        lo = max(l1, ceil_div(l2 + q * P, A))
        hi = min(r1, (r2 + q * P) // A)
        if lo <= hi:
            parts.append(np.arange(lo, hi + 1, dtype=np.int64))
    return np.concatenate(parts) if parts else np.zeros(0, dtype=np.int64)


# ---------------------------------------------------------------- variants
def V(name, picks, n_seq=None, A=16807, direction="back", order=EYE, nadv=None, kind="exact", extra=None):
    m = len(picks)
    if n_seq is None:
        n_seq = [82 - k for k in range(m)]
    if nadv is None:
        nadv = [1] * m
    return dict(name=name, picks=picks, n_seq=n_seq, A=A, direction=direction, order=order, nadv=nadv,
                kind=kind, extra=extra)


VARIANTS = [
    V("V01_T_exact", ["T"] * 9),
    V("V02_T_nolla_double", ["Td"] * 9),
    V("V03_T_cuda_const", ["Tc"] * 9),
    V("V04_T_float32", ["Tf"] * 9),
    V("V05_R_exact", ["R"] * 9),
    V("V06_R_float32", ["Rf"] * 9),
    V("V07_floor_iu_Sattolo", ["S"] * 9),
    V("V08_1plus_floor_iu", ["S1"] * 9),
    V("V09_T_skip_before_ninth", ["T"] * 9, nadv=[1] * 8 + [2]),
    V("V10_T_ninth_from_other_end", ["T"] * 8 + ["Trev"]),
    V("V11_T_E1_not_dealt", ["T"] * 8),
    V("V12_T_E1_is_slot0", ["T"] * 8, extra="slot0"),
    V("V13_T_reversed_order", ["T"] * 9, order=tuple(reversed(EYE))),
    V("V14_R_reversed_order", ["R"] * 9, order=tuple(reversed(EYE))),
    V("V15_forward_T", ["T"] * 9, direction="fwd"),
    V("V16_forward_R", ["R"] * 9, direction="fwd"),
    V("V17_A48271_T", ["T"] * 9, A=48271),
    V("V18_A48271_R", ["R"] * 9, A=48271),
    V("V19_T_E_then_W_order", ["T"] * 9, order=EW_ORDER),
    V("V20_R_E_then_W_order", ["R"] * 9, order=EW_ORDER),
    V("V21_T_any_order", ["T"] * 9, kind="any"),
    V("V22_R_any_order", ["R"] * 9, kind="any"),
]


def map_order(v, tup):
    """Re-express a null tuple (given in E1..E5 natural roles) in the variant's message order."""
    if v["order"] == EYE:
        return tuple(tup)
    if v["order"] == tuple(reversed(EYE)):
        return tuple(reversed(tup))
    if v["order"] == EW_ORDER:
        return tuple(tup[k] for k in (0, 2, 4, 6, 8, 1, 3, 5, 7))
    raise ValueError


def dealt_cards(v, tup):
    """Cards in dealing order (first dealt first). Backward: slot 82 first = last element of the order."""
    o = map_order(v, tup)
    if v["direction"] == "back":
        return list(reversed(o))  # slot 82 gets o[8]
    return list(o)  # forward: slot 0 gets o[0]


def required_offsets(v, cards):
    deck = list(range(83))
    req = []
    for k, c in enumerate(cards):
        if v["direction"] == "back":
            i = 82 - k
            j = deck.index(c)
            if j > i:
                return None
            req.append(j)
        else:
            i = k
            j = deck.index(c)
            if j < i:
                return None
            req.append(j - i)
        deck[i], deck[j] = deck[j], deck[i]
    return req


def count_exact(v, tup):
    """Surviving states per depth (exact order) and the list of full survivors (start states)."""
    m = len(v["picks"])
    cards = dealt_cards(v, tup)[:m]
    req = required_offsets(v, cards)
    A = v["A"]
    counts = [0] * (m + 1)
    if req is None:
        return counts[1:], []
    l1, r1 = interval(v["picks"][0], v["n_seq"][0], req[0])
    l2, r2 = interval(v["picks"][1], v["n_seq"][1], req[1])
    counts[1] = max(0, r1 - l1 + 1)
    x = two_step(l1, r1, l2, r2, A)  # x = state used by pick 1
    counts[2] = int(x.size)
    s = (A * x) % P  # state used by pick 2
    start = x
    for k in range(2, m):
        for _ in range(v["nadv"][k]):
            s = (A * s) % P
        j = PICKS[v["picks"][k]](v["n_seq"][k], s)
        keep = j == req[k]
        s, start = s[keep], start[keep]
        counts[k + 1] = int(s.size)
    s0 = [int(z) for z in (start * pow(A, -1, P)) % P]
    if v["extra"] == "slot0" and s0:
        ok = []
        for st in s0:
            d = scalar_deal(v, st, full=True)
            ok.append(d[0] == tup[0])
        counts.append(sum(ok))
        s0 = [st for st, o in zip(s0, ok) if o]
    return counts[1:], s0


def scalar_deal(v, s0, full=False):
    """Direct scalar shuffle from start state s0 under the variant's picks (for checks)."""
    A = v["A"]
    deck = list(range(83))
    s = s0
    m = 82 if full else len(v["picks"])
    for k in range(m):
        nk = v["nadv"][k] if k < len(v["nadv"]) else 1
        for _ in range(nk):
            s = (A * s) % P
        pname = v["picks"][k] if k < len(v["picks"]) else v["picks"][0]
        n = v["n_seq"][k] if k < len(v["n_seq"]) else 82 - k
        off = int(PICKS[pname](n, np.array([s], dtype=np.int64))[0])
        if v["direction"] == "back":
            i, j = 82 - k, off
        else:
            i, j = k, k + off
        deck[i], deck[j] = deck[j], deck[i]
    return deck


def count_any(v, tup):
    """Backward deal, any order: survivors per depth whose first k dealt cards all lie in the set."""
    S = set(tup)
    isin = np.zeros(83, dtype=bool)
    isin[list(S)] = True
    pk = v["picks"][0]
    A = v["A"]
    counts = [0] * 10
    full = []  # (start state, tail tuple slot74..82)
    eight = []
    for c1 in sorted(S):
        j1 = c1
        l1, r1 = interval(pk, 82, j1)
        counts[1] += r1 - l1 + 1
        d1 = list(range(83))
        d1[82], d1[j1] = d1[j1], d1[82]
        for c2 in sorted(S - {d1[82]}):
            j2 = d1.index(c2)
            l2, r2 = interval(pk, 81, j2)
            x = two_step(l1, r1, l2, r2, A)
            counts[2] += x.size
            d2 = d1.copy()
            d2[81], d2[j2] = d2[j2], d2[81]
            d2a = np.array(d2, dtype=np.int16)
            s = (A * ((A * x) % P)) % P  # state for pick 3
            j3 = PICKS[pk](80, s)
            keep = isin[d2a[j3]]
            s, x, j3 = s[keep], x[keep], j3[keep]
            counts[3] += s.size
            if s.size == 0:
                continue
            decks = np.tile(d2a, (s.size, 1))
            rows = np.arange(s.size)
            tmp = decks[rows, j3].copy()
            decks[rows, j3] = decks[rows, 80]
            decks[rows, 80] = tmp
            for i in range(79, 73, -1):
                s = (A * s) % P
                j = PICKS[pk](i, s)
                rows = np.arange(s.size)
                keep = isin[decks[rows, j]]
                s, x, j, decks = s[keep], x[keep], j[keep], decks[keep]
                counts[83 - i] += s.size
                if s.size == 0:
                    break
                rows = np.arange(s.size)
                tmp = decks[rows, j].copy()
                decks[rows, j] = decks[rows, i]
                decks[rows, i] = tmp
                if i == 75:
                    for xx, dd in zip(x, decks):
                        eight.append((int((int(xx) * pow(A, -1, P)) % P), tuple(int(c) for c in dd[75:])))
            if s.size:
                for xx, dd in zip(x, decks):
                    full.append((int((int(xx) * pow(A, -1, P)) % P), tuple(int(c) for c in dd[74:])))
    return [int(c) for c in counts[1:]], full, eight


def main():
    out = sys.argv[1]
    rng = np.random.default_rng(677)
    nulls = [tuple(int(c) for c in rng.choice(83, 9, replace=False)) for _ in range(100)]
    res = dict(eye=EYE, seed=SEED, null_rng="numpy default_rng(677), 100 x choice(83, 9, replace=False)",
               nulls=nulls, variants={})
    t0 = time.time()
    for v in VARIANTS:
        tv = time.time()
        rec = dict(picks=v["picks"], A=v["A"], direction=v["direction"], order=list(v["order"]),
                   nadv=v["nadv"], kind=v["kind"], extra=v["extra"])
        if v["kind"] == "exact":
            c, surv = count_exact(v, EYE)
            rec["eye_counts"] = c
            rec["eye_survivors"] = surv
            deal = scalar_deal(v, SEED)
            m = len(v["picks"])
            cards = dealt_cards(v, EYE)[:m]
            slots = [82 - k for k in range(m)] if v["direction"] == "back" else list(range(m))
            got = [deal[sl] for sl in slots]
            depth = 0
            for g, w in zip(got, cards):
                if g != w:
                    break
                depth += 1
            rec["seed_234899046_dealt"] = got
            rec["seed_234899046_depth"] = depth
            nc = [count_exact(v, t)[0] for t in nulls]
            rec["null_counts"] = nc
        else:
            c, full, eight = count_any(v, EYE)
            rec["eye_counts"] = c
            rec["eye_full"] = full
            rec["eye_eight"] = eight
            nres = [count_any(v, t) for t in nulls]
            rec["null_counts"] = [r[0] for r in nres]
            rec["null_full"] = [r[1] for r in nres]
            rec["null_eight_n"] = [len(r[2]) for r in nres]
        rec["seconds"] = round(time.time() - tv, 2)
        res["variants"][v["name"]] = rec
        print(v["name"], rec["eye_counts"], rec.get("seed_234899046_depth"), rec["seconds"], flush=True)
    res["total_seconds"] = round(time.time() - t0, 1)
    with open(out + "/menu_counts.json", "w") as f:
        json.dump(res, f)


if __name__ == "__main__":
    main()
