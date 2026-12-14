"""W773F library: near-class activity x reader sweep with a per-statistic (min-p) rule; D versus random decks.

Builds on W773's plant model and statistics (scripts/work/W773/w773lib.py, imported unchanged from SRC) with one
declared change: E4/E5 plaintexts stay copied through c42 (first plaintext parting c43, not c32), so that W767's
13-moved-card count M18 (E4/E5 c25..c42) is measured on the same premise it was defined on.
"""
import os
import random
import sys
from operator import itemgetter

HERE = os.path.dirname(os.path.abspath(__file__))
SRC = os.path.join(HERE, "src")
os.environ["W773_SRC"] = SRC
sys.path.insert(0, SRC)
import w773lib as L  # noqa: E402

NC = 83
PACTS = (0.5, 0.75, 1.0)
READERS = ("pre", "post")
VARIANTS = [f"NC{round(a * 100)}{r}" for a in PACTS for r in READERS] + ["d0"]
E45_END = 42          # E4/E5 copy run through c42 (declared change vs W773's c31)


# ------------------------------------------------------------------ plant model (W773's, E4/E5 copy to c42)
def build_uf(ks, version):
    uf = L.UF()
    k1, k2, k3, k4 = ks
    ed1 = set(range(25, 25 + k1)) | set(range(33, 33 + k2))
    ed2 = set(range(21, 21 + k3)) | set(range(28, 28 + k4))
    for (i, j), s in L.SPRE.items():
        if (i, j) == (0, 1):
            for c in range(1, 50):
                if c not in ed1:
                    uf.union(L.node(0, c), L.node(1, c))
        elif (i, j) == (6, 8):
            for c in range(1, E45_END + 1):
                if c not in ed2:
                    uf.union(L.node(6, c), L.node(8, c))
        else:
            for c in range(1, s + 1):
                uf.union(L.node(i, c), L.node(j, c))
    if version == "P":
        for _id, A, a, B, b, Ln in L.ATLAS:
            for t in range(Ln):
                uf.union(L.node(A, a + t), L.node(B, b + t))
    edits = {1: [(25, k1), (33, k2)], 8: [(21, k3), (28, k4)]}
    return uf, edits


L.build_uf = build_uf
L.REQ[8] = [(p, c) if (p, c) != (6, 32) else (6, E45_END + 1) for p, c in L.REQ[8]]
assert (6, E45_END + 1) in L.REQ[8] and (6, 32) not in L.REQ[8]


# ------------------------------------------------------------------ keys and encoders
def nc_key(A, rng, pact, reader):
    """Key-level rejection: an inactive letter whose read value collides (post reader only) restarts the key."""
    while True:
        k = _nc_key(A, rng, pact, reader)
        if k is not None:
            return k


def _nc_key(A, rng, pact, reader):
    """W767 make_key('NC..') logic with free activity; reader 'pre' = W767 (emit S[r_a] then update);
    'post' = update then emit S'[r_a] (= S[v_a], v_a = U_a(r_a)); its key needs V disjoint from R, V distinct."""
    R = rng.sample(range(NC), A)
    Rset = set(R)
    comp = [p for p in range(NC) if p not in Rset]
    imgR = rng.sample(comp, A)
    used = set(imgR)
    rest_img = [p for p in range(NC) if p not in used]
    rng.shuffle(rest_img)
    S = [None] * NC
    for r, v in zip(R, imgR):
        S[r] = v
    for p, v in zip(comp, rest_img):
        S[p] = v
    U = []
    V = set()
    for a in range(A):
        on = rng.random() < pact
        while True:
            T = list(range(NC))
            if on:
                i, j = rng.sample(range(NC), 2)
                T[i], T[j] = T[j], T[i]
            Ua = [S[T[p]] for p in range(NC)]
            if reader == "pre":
                ok = all(Ua[r] != R[a] for r in R)
            else:
                va = Ua[R[a]]
                ok = va not in Rset and va not in V
            if ok:
                break
            if not on:
                return None
        if reader == "post":
            V.add(Ua[R[a]])
        U.append(Ua)
    return {"slots": R, "U": [itemgetter(*u) for u in U], "Ulist": U}


def encode_nc(key, text, deck, reader):
    slots, U = key["slots"], key["U"]
    S = list(deck)
    out = []
    if reader == "pre":
        for x in text:
            out.append(S[slots[x]])
            S = U[x](S)
    else:
        for x in text:
            S = U[x](S)
            out.append(S[slots[x]])
    return out


def enc_d0(texts, rng, K, deck):
    """W773's d0 (clock-only key, SD read) on an arbitrary start deck."""
    pos = [0] * NC
    for i, c in enumerate(deck):
        pos[c] = i
    tabs = {}
    rows = []
    for tx in texts:
        prev = deck[0]
        out = [-1]
        for t, x in enumerate(tx):
            v = tabs.get(t)
            if v is None:
                v = rng.sample(range(82), K)
                tabs[t] = v
            y = v[x]
            g = deck[y] if y < pos[prev] else deck[y + 1]
            out.append(g)
            prev = g
        rows.append(out)
    return rows


def encode_variant(var, rng, texts, lang, deck):
    K = len(L.TEXT[lang][1])
    if var == "d0":
        return enc_d0(texts, rng, K, deck)
    pact = int(var[2:-3 if var.endswith("pre") else -4]) / 100
    reader = "pre" if var.endswith("pre") else "post"
    key = nc_key(K, rng, pact, reader)
    rows = []
    for tx in texts:
        g = encode_nc(key, tx, deck, reader)
        rows.append([-1] + g)
    return rows


# ------------------------------------------------------------------ statistics
def m18(rows):
    """W767's M18 on E4/E5: distinct glyphs in unequal aligned pairs over the 18 cells starting at the first
    3-equal run after the c21 fork (c21 + X3); c25 if censored. Eye: c25..c42 -> 13."""
    X3 = L.fork_X(rows)[2]
    st = 21 + (X3 if X3 is not None else 4)
    cards = set()
    for c in range(st, st + 18):
        if rows[6][c] != rows[8][c]:
            cards.add(rows[6][c])
            cards.add(rows[8][c])
    return len(cards)


def stats(rows):
    X = L.fork_X(rows)
    return {"X": [-1 if x is None else x for x in X], "S2": L.s2(rows), "S3": L.s3(rows), "S4": L.s4(rows),
            "S5s": L.s5s(rows), "S6": L.s6(rows), "M18": m18(rows), "S5": L.s5(rows)}


def random_decks(k=8, seed=77373):
    """D[0:74] uniformly permuted, D[74:83] fixed (header convention)."""
    rng = random.Random(seed)
    out = []
    for _ in range(k):
        head = list(L.D[:74])
        rng.shuffle(head)
        out.append(head + list(L.D[74:]))
    return out
