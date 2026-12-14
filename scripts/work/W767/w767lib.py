"""W767 library: D-started card-deck laws, Kalevala edits, fork lengths, decision statistics.

Standard library only. SRC (folder with w679.py, w721lib.py, w758flib.py, w766lib.py, kal_en.txt, kal_fi.txt,
messages.json, trigrams.csv, deck.json) is passed to init().
"""
import json
import math
import os
import random
import sys
from operator import itemgetter

NC = 83
BURN = 20
PLEN = 80          # passage length: 20 burn-in + 60
WIN = 40           # X_Q searched for r <= 40
QS = (3, 4, 13)
EYE_FORKS = [(4, 4), (4, 13), (4, 3), (1, 3)]   # (L, Q) per fork, recomputed from data in eyes.py

W679_LAWS = ["U%d" % i for i in range(18)]
LAWS = ["W679:" + u for u in W679_LAWS] + ["M:U0", "M:U1", "RT", "RTH", "NC50", "NC100"]
CONTROLS = ["SD0", "ROT"]
SINGLE_SWAP = ["W679:U6", "W679:U16", "W679:U17", "RT", "RTH", "NC50", "NC100"]

G = {}   # globals filled by init()


def init(src):
    sys.path.insert(0, src)
    import w679  # noqa
    import w721lib  # noqa
    import w766lib  # noqa
    G["w679"] = w679
    G["w721"] = w721lib
    G["w766"] = w766lib
    dk = w721lib.decks()
    D = w766lib.replay_deck()
    assert D == w679.D == dk["D"]
    assert json.load(open(os.path.join(src, "deck.json")))  # presence
    G["D"], G["D9"] = D, dk["D9"]
    G["N"] = w679.N
    G["ROWS"] = w679.ROWS
    G["STREAM"] = w679.STREAM
    G["text"] = {}
    for lang in ("en", "fi"):
        t, al = w766lib.normalise(os.path.join(src, "kal_%s.txt" % lang), lang == "fi")
        G["text"][lang] = (t, al)
    return G


# ------------------------------------------------------------------ keys
def make_key(law, A, rng):
    if law.startswith("W679:") or law in ("RT", "RTH", "ROT"):
        key = {"slots": rng.sample(range(NC), A)}
        if law in ("RT", "RTH"):
            key["tr"] = [tuple(rng.sample(range(NC), 2)) for _ in range(A)]
            if law == "RTH":
                key["on"] = [rng.random() < 0.5 for _ in range(A)]
            else:
                key["on"] = [True] * A
        return key
    if law.startswith("M:"):
        return {"ys": rng.sample(range(82), A)}
    if law in ("NC50", "NC100"):
        pact = 0.5 if law == "NC50" else 1.0
        R = rng.sample(range(NC), A)
        Rset = set(R)
        comp = [p for p in range(NC) if p not in Rset]
        imgR = rng.sample(comp, A)              # S(R) injectively into the complement of R
        rest_dom = comp
        used = set(imgR)
        rest_img = [p for p in range(NC) if p not in used]
        rng.shuffle(rest_img)
        S = [None] * NC
        for r, v in zip(R, imgR):
            S[r] = v
        for p, v in zip(rest_dom, rest_img):
            S[p] = v
        assert sorted(S) == list(range(NC))
        U = []
        for a in range(A):
            on = rng.random() < pact
            while True:
                T = list(range(NC))
                if on:
                    i, j = rng.sample(range(NC), 2)
                    T[i], T[j] = T[j], T[i]
                Ua = [S[T[p]] for p in range(NC)]
                if all(Ua[r] != R[a] for r in R):
                    break
            U.append(Ua)
        return {"slots": R, "U": [itemgetter(*u) for u in U], "Ulist": U}
    if law == "SD0":
        return {}
    raise ValueError(law)


# ------------------------------------------------------------------ encoders
def start_deck(law, base, frame):
    S = list(base)
    if law.startswith("M:") and frame == "c3":
        r = S.index(5)
        S[0], S[r] = S[r], S[0]
    return S


def encode(law, key, text, S, Dk, ctx):
    """Encode letters from deck S (modified in place or replaced). Dk = D key material.
    ctx: dict with gathers. Returns (glyphs, final deck)."""
    out = []
    ap = out.append
    if law.startswith("W679:"):
        u = law[5:]
        slots = key["slots"]
        gD, gN, ROWS = ctx["gD"], ctx["gN"], ctx["gROWS"]
        cur = 0
        STREAM = G["STREAM"]
        for x in text:
            r = slots[x]
            ap(S[r])
            if u == "U0":
                pass
            elif u == "U1":
                S[0], S[r] = S[r], S[0]
            elif u == "U2":
                S.insert(0, S.pop(r))
            elif u == "U3":
                S.append(S.pop(r))
            elif u == "U4":
                S = S[r:] + S[:r]
            elif u == "U5":
                S = S[r + 1:] + S[:r + 1]
            elif u == "U6":
                k = (r + 1) % NC
                S[r], S[k] = S[k], S[r]
            elif u == "U7":
                S[r], S[82] = S[82], S[r]
            elif u == "U8":
                S.insert(0, S.pop())
            elif u == "U9":
                S = list(gD(S))
            elif u == "U10":
                S[0], S[r] = S[r], S[0]
                S = list(gD(S))
            elif u == "U11":
                S[0], S[r] = S[r], S[0]
                S = list(gN(S))
            elif u == "U12":
                j = STREAM[cur] % NC
                cur += 1
                S[r], S[j] = S[j], S[r]
            elif u == "U13":
                S = list(gN(S))
            elif u == "U14":
                S = list(ROWS[r](S))
            elif u == "U15":
                S[0], S[r] = S[r], S[0]
                S = list(ROWS[r](S))
            elif u == "U16":
                k = Dk[r] % NC
                S[r], S[k] = S[k], S[r]
            elif u == "U17":
                S.insert(0, S.pop())
                k = Dk[r] % NC
                S[r], S[k] = S[k], S[r]
            else:
                raise ValueError(u)
        return out, S
    if law.startswith("M:"):
        rot = law.endswith("U1")
        ys = key["ys"]
        for x in text:
            r = ys[x] + 1
            c = S[r]
            ap(c)
            S[r] = S[0]
            S[0] = c
            if rot:
                kk = r % 82
                S = [S[0]] + S[1 + kk:] + S[1:1 + kk]
        return out, S
    if law in ("RT", "RTH"):
        slots, tr, on = key["slots"], key["tr"], key["on"]
        for x in text:
            ap(S[slots[x]])
            if on[x]:
                a, b = tr[x]
                S[a], S[b] = S[b], S[a]
        return out, S
    if law in ("NC50", "NC100"):
        slots, U = key["slots"], key["U"]
        for x in text:
            ap(S[slots[x]])
            S = list(U[x](S))
        return out, S
    if law == "ROT":
        slots = key["slots"]
        for x in text:
            ap(S[slots[x]])
            if x:
                S = S[x:] + S[:x]
        return out, S
    raise ValueError(law)


def encode_sd0(inj, text, B, pos):
    """memory-0: per clock injection inj[t][x] -> y in 0..81, glyph = (B minus predecessor)[y]."""
    out = []
    prev = B[0]
    for t, x in enumerate(text):
        y = inj[t][x]
        g = B[y] if y < pos[prev] else B[y + 1]
        out.append(g)
        prev = g
    return out


def make_ctx(Dk):
    return {"gD": itemgetter(*Dk), "gN": itemgetter(*G["N"]),
            "gROWS": [itemgetter(*row) for row in G["ROWS"]]}


# ------------------------------------------------------------------ edits and fork statistics
def make_pair(rng, text, k):
    n = len(text)
    st = rng.randrange(n - PLEN - 1)
    a = text[st:st + PLEN]
    e = BURN
    while True:
        r = rng.randrange(n - k)
        rep = text[r:r + k]
        if rep[0] != a[e] and rep[-1] != a[e + k - 1]:
            break
    b = a[:e] + rep + a[e + k:]
    return a, b


def has_double(g):
    return any(g[i] == g[i - 1] for i in range(1, len(g)))


def xq(diff, Q):
    """diff: list of booleans over offsets 0..59 (True = differ). X_Q or None (censored)."""
    for r in range(1, WIN + 1):
        if r + Q > len(diff):
            return None
        if not any(diff[r:r + Q]):
            return r
    return None


def longest_eq_run(diff, start=1):
    best = run = 0
    for d in diff[start:]:
        if d:
            run = 0
        else:
            run += 1
            if run > best:
                best = run
    return best


def m18(ga, gb, e, x3):
    """distinct cards in unequal pairs over the 18 cells starting at offset x3."""
    cards = set()
    for c in range(e + x3, e + x3 + 18):
        if ga[c] != gb[c]:
            cards.add(ga[c])
            cards.add(gb[c])
    return len(cards)


def one_trial(law, A, rng, text, base, Dk, ctx, frame, k):
    """Returns (record or None if double, ga, gb, plaintexts)."""
    a, b = make_pair(rng, text, k)
    if law == "SD0":
        inj = [rng.sample(range(82), A) for _ in range(PLEN)]
        pos = ctx["pos"]
        ga = encode_sd0(inj, a, base, pos)
        gb = encode_sd0(inj, b, base, pos)
        SA = SB = None
        key = inj
    else:
        key = make_key(law, A, rng)
        ga, SA = encode(law, key, a, start_deck(law, base, frame), Dk, ctx)
        gb, SB = encode(law, key, b, start_deck(law, base, frame), Dk, ctx)
    if has_double(ga) or has_double(gb):
        return None, (a, b, key, ga, gb)
    diff = [ga[BURN + i] != gb[BURN + i] for i in range(PLEN - BURN)]
    X = {Q: xq(diff, Q) for Q in QS}
    moved = None if SA is None else sum(1 for s in range(NC) if SA[s] != SB[s])
    rec = dict(X=X, run13=longest_eq_run(diff, 1) >= 13, moved=moved,
               merged=(moved == 0) if moved is not None else None,
               m18=(m18(ga, gb, BURN, X[3]) if X[3] is not None and X[3] <= 4 else None),
               first_differs=diff[0])
    return rec, (a, b, key, ga, gb)


# ------------------------------------------------------------------ statistics (W758F's, copied)
def binom_cdf(c, n, u):
    if u <= 0:
        return 1.0
    if u >= 1:
        return 1.0 if c >= n else 0.0
    lu, l1 = math.log(u), math.log1p(-u)
    if c >= n * u:
        return 1.0 - _sum_terms(c + 1, n, u, lu, l1, up=True)
    return min(1.0, _sum_terms(c, n, u, lu, l1, up=False))


def _sum_terms(i0, n, u, lu, l1, up):
    if i0 < 0 or i0 > n:
        return 0.0
    t = math.exp(math.lgamma(n + 1) - math.lgamma(i0 + 1) - math.lgamma(n - i0 + 1) + i0 * lu + (n - i0) * l1)
    tot, i = t, i0
    r = (1 - u) / u
    while True:
        if up:
            if i == n:
                break
            t *= (n - i) / (i + 1) / r
            i += 1
        else:
            if i == 0:
                break
            t *= i / (n - i + 1) * r
            i -= 1
        tot += t
        if t < 1e-17 * tot:
            break
    return tot


def cp_upper(c, n, alpha=0.005):
    if n == 0:
        return 1.0
    if c >= n:
        return 1.0
    lo, hi = c / n, 1.0
    for _ in range(60):
        mid = (lo + hi) / 2
        if binom_cdf(c, n, mid) > alpha:
            lo = mid
        else:
            hi = mid
    return hi


def fisher_bound(T, m=4):
    if T <= 0:
        return 0.0
    if T >= 1:
        return 1.0
    L = -math.log(T)
    return min(1.0, T * sum(L ** i / math.factorial(i) for i in range(m)))
