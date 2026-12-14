"""W721 library: can one linear feedback rule over past deck ranks preserve the repeated passages?

Family (fixed before the eye run):
  x[t] = y[t] + sum_{j=1..L} h[j] * y[t-j] + k[t]  (mod 82), zero prehistory (y[t-j] = 0 for t-j < 0),
  t = zero-based payload clock (t = c - start, start = 1 or 3), h shared by all panels, k either constant
  (cancels in every comparison) or one arbitrary digit per clock shared by all panels.
  Each plaintext letter has one fixed x. A copy hypothesis says x is equal on a set of aligned event pairs.
Rank rules y (deck B fixed, reset per panel, common start):
  SD  : stable deletion index of c in B with the preceding glyph removed (first event: B[0] at c1, 5 at c3).
  M   : W701 machine, r = slot of c (r = 0 rejected), y = r - 1, swap slots 0 and r, U1 also rotates
        slots 1..82 left by r; F2 = c3 start with 5 swapped into slot 0, F3 = c1 start, B untouched.
Z/82 = Z/2 x Z/41, so the system is solved over GF(2) and GF(41) separately (CRT).
"""
import csv
import json
import random

import numpy as np

P = 2147483647
S0 = 234899046
N = 83
MOD = 82
PRIMES = (2, 41)
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
IDX = {s: i for i, s in enumerate(SHORT)}
import os
ROOT = os.environ.get("W721_ROOT", ".")  # repository root
OUTDIR = os.environ.get("W721_OUT", os.path.join(ROOT, "generated", "work_W721"))
MSG_PATH = os.path.join(ROOT, "data/derived/messages.json")
TRI_PATH = os.path.join(ROOT, "data/derived/trigrams.csv")
ATLAS_PATH = os.path.join(ROOT, "results/eye_passage_context_atlas_20261029/ATLAS.json")
KAL_EN = os.path.join(ROOT, "data/reference_texts/kalevala_english_pg5186.txt")
KAL_FI = os.path.join(ROOT, "data/reference_texts/kalevala_finnish_pg7000.txt")


# ---------------------------------------------------------------- data
def load_messages(path=MSG_PATH):
    d = json.load(open(path))["messages"]
    return [list(d[n]["values"]) for n in NAMES]


def load_trigrams(path=TRI_PATH):
    out = {n: {} for n in NAMES}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            dg = row["digits_base5"]
            out[row["message"]][int(row["index"])] = int(dg[0]) * 25 + int(dg[1]) * 5 + int(dg[2])
    return [[out[n][i] for i in range(len(out[n]))] for n in NAMES]


def shuffle(nswaps, seed=S0):
    deck = list(range(N))
    s = seed
    for i in range(82, 82 - nswaps, -1):
        s = 16807 * s % P
        j = (i * s + P // 2) // P
        deck[i], deck[j] = deck[j], deck[i]
    return deck, s


def decks():
    d9, s9 = shuffle(9)
    d, s = shuffle(82)
    assert s9 == 1465118639 and s == 278659395, (s9, s)
    assert d[74:] == [50, 80, 36, 76, 63, 34, 27, 77, 33] == d9[74:]
    return {"D9": d9, "D": d}


def random_head_decks(B, n, seed):
    rng = random.Random(seed)
    out = []
    for _ in range(n):
        head = list(B[:74])
        rng.shuffle(head)
        out.append(head + list(B[74:]))
    return out


# ---------------------------------------------------------------- rank rules
YRULES = [("SD", f) for f in ("c1", "c3")] + [("M", f + u) for f in ("F2", "F3") for u in ("U0", "U1")]


def start_of(kind, frame):
    if kind == "SD":
        return 1 if frame == "c1" else 3
    return 3 if frame.startswith("F2") else 1


def y_sd(B, msg, start):
    ys = []
    for c in range(start, len(msg)):
        prev = (B[0] if start == 1 else msg[2]) if c == start else msg[c - 1]
        lst = [card for card in B if card != prev]
        ys.append(lst.index(msg[c]))
    return ys, None


def y_machine(B, msg, frame):
    start = 3 if frame.startswith("F2") else 1
    rotate = frame.endswith("U1")
    deck = list(B)
    if frame.startswith("F2"):
        r = deck.index(msg[2])
        deck[0], deck[r] = deck[r], deck[0]
    pos = [0] * N
    for i, c in enumerate(deck):
        pos[c] = i
    ys = []
    for t, c in enumerate(msg[start:]):
        r = pos[c]
        if r == 0:
            return ys, t  # top read: rank rule fails from clock t on
        ys.append(r - 1)
        a, b = deck[0], deck[r]
        deck[0], deck[r] = b, a
        pos[b], pos[a] = 0, r
        if rotate:
            k = r % 82
            if k:
                tail = deck[1:]
                tail = tail[k:] + tail[:k]
                deck = [deck[0]] + tail
                for i in range(1, N):
                    pos[deck[i]] = i
    return ys, None


def y_streams(B, msgs, rule):
    kind, frame = rule
    out, fails = [], []
    for m in msgs:
        if kind == "SD":
            ys, f = y_sd(B, m, 1 if frame == "c1" else 3)
        else:
            ys, f = y_machine(B, m, frame)
        out.append(ys)
        fails.append(f)
    return out, fails


# ---------------------------------------------------------------- forward encoders (planted controls)
def enc_sd(B, ys, start, head):
    """head = msg[:start] verbatim (c0 external, plus 66,5 for c3)."""
    msg = list(head)
    for t, y in enumerate(ys):
        c = start + t
        prev = (B[0] if start == 1 else msg[2]) if c == start else msg[c - 1]
        lst = [card for card in B if card != prev]
        msg.append(lst[y])
    return msg


def enc_machine(B, ys, frame, head):
    rotate = frame.endswith("U1")
    slot = list(B)
    if frame.startswith("F2"):
        r = slot.index(head[2])
        slot[0], slot[r] = slot[r], slot[0]
    msg = list(head)
    for y in ys:
        r = y + 1
        c = slot[r]
        msg.append(c)
        slot[0], slot[r] = c, slot[0]
        if rotate:
            tail = slot[1:]
            kk = r % 82
            tail = tail[kk:] + tail[:kk]
            slot = [slot[0]] + tail
    return msg


# ---------------------------------------------------------------- hypotheses
def atlas_pairs(path=ATLAS_PATH):
    a = json.load(open(path))
    out = {}
    for r in a["rows"]:
        (a0, a1), (b0, b1) = r["coordinates"]
        A, Bd = r["bodies"]
        assert a1 - a0 == b1 - b0 == r["length"] and b0 - a0 == r["offset"]
        # body offset -> c = offset + 1
        out[r["id"]] = [((IDX[A], a0 + i + 1), (IDX[Bd], b0 + i + 1)) for i in range(r["length"])]
    return out


RUN13 = [((0, c), (1, c)) for c in range(37, 50)]
RUN4 = [((0, c), (1, c)) for c in range(29, 33)]


def hypotheses(atl):
    H = {}
    H["R13"] = list(RUN13)
    H["R13+R4"] = RUN13 + RUN4
    groups = {
        "P01-05": ["P%02d" % i for i in range(1, 6)],
        "P06-08": ["P06", "P07", "P08"],
        "P09-17": ["P%02d" % i for i in range(9, 18)],
        "P06-17": ["P%02d" % i for i in range(6, 18)],
    }
    for g, ids in groups.items():
        H[g] = [e for i in ids for e in atl[i]]
    for i in sorted(atl):
        H[i] = list(atl[i])
    for g, ids in groups.items():
        H[g + "+R"] = [e for i in ids for e in atl[i]] + RUN13 + RUN4
    return H


def windows_of(pairs):
    """Per body, the c positions used (for alignment shuffles)."""
    w = {}
    for (a, ca), (b, cb) in pairs:
        w.setdefault(a, set()).add(ca)
        w.setdefault(b, set()).add(cb)
    return w


# ---------------------------------------------------------------- equation building
class UF:
    def __init__(self):
        self.p = {}

    def find(self, x):
        self.p.setdefault(x, x)
        while self.p[x] != x:
            self.p[x] = self.p[self.p[x]]
            x = self.p[x]
        return x

    def union(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            if rb < ra:
                ra, rb = rb, ra
            self.p[rb] = ra


def classes(pairs):
    uf = UF()
    for a, b in pairs:
        uf.union(a, b)
    cl = {}
    for e in list(uf.p):
        cl.setdefault(uf.find(e), []).append(e)
    return [sorted(v) for v in cl.values() if len(v) > 1]


def class_edges(pairs, start, ys, fails):
    """Spanning-tree comparisons inside each copy class, in payload clocks.
    Returns list of (tA, tB, panelA, panelB) or raises ValueError('topread') / ('range')."""
    edges = []
    for cl in classes(pairs):
        rep = cl[0]
        for e in cl[1:]:
            edges.append((rep, e))
    out = []
    for (pa, ca), (pb, cb) in edges:
        ta, tb = ca - start, cb - start
        if ta < 0 or tb < 0:
            raise ValueError("range")
        for pn, tt in ((pa, ta), (pb, tb)):
            if fails[pn] is not None and tt >= fails[pn]:
                raise ValueError("topread")
            if tt >= len(ys[pn]):
                raise ValueError("range")
        out.append((ta, tb, pa, pb))
    return out


def raw_rows(edges, ys, Lcap):
    """Row for x[A,tA] - x[B,tB] = 0: coeff_j = y_A[tA-j] - y_B[tB-j], rhs = y_B[tB] - y_A[tA]."""
    n = len(edges)
    A = np.zeros((n, Lcap), dtype=np.int64)
    b = np.zeros(n, dtype=np.int64)
    pads = {}
    js = np.arange(1, Lcap + 1)
    for i, (ta, tb, pa, pb) in enumerate(edges):
        for pn in (pa, pb):
            if pn not in pads:
                pads[pn] = np.concatenate([np.zeros(Lcap, dtype=np.int64), np.asarray(ys[pn], dtype=np.int64)])
        A[i] = pads[pa][Lcap + ta - js] - pads[pb][Lcap + tb - js]
        b[i] = ys[pb][tb] - ys[pa][ta]
    return A, b


def rank_at(A, b, p, L):
    """(rank of the first L columns, consistent?) mod p by full forward elimination."""
    A = (A[:, :L] % p).copy()
    b = (b % p).copy()
    n = A.shape[0]
    r = 0
    for col in range(A.shape[1]):
        if r >= n:
            break
        nz = np.flatnonzero(A[r:, col])
        if not nz.size:
            continue
        piv = r + int(nz[0])
        A[[r, piv]] = A[[piv, r]]; b[[r, piv]] = b[[piv, r]]
        inv = pow(int(A[r, col]), p - 2, p)
        A[r] = A[r] * inv % p; b[r] = b[r] * inv % p
        f = A[r + 1:, col].copy()
        A[r + 1:] = (A[r + 1:] - np.outer(f, A[r])) % p
        b[r + 1:] = (b[r + 1:] - f * b[r]) % p
        r += 1
    return r, not b[r:].any()


def eliminate_clocks(edges, A, b):
    """Per-clock k: equation k[tA] - k[tB] + A_i h = b_i. Spanning forest on clocks; return cycle rows."""
    adj = {}
    for i, (ta, tb, _, _) in enumerate(edges):
        adj.setdefault(ta, []).append(i)
        adj.setdefault(tb, []).append(i)
    pot = {}
    tree = set()
    for root in sorted(adj):
        if root in pot:
            continue
        pot[root] = (np.zeros(A.shape[1], dtype=np.int64), 0)
        stack = [root]
        while stack:
            u = stack.pop()
            for i in adj[u]:
                ta, tb = edges[i][0], edges[i][1]
                if ta == tb:
                    continue
                if ta in pot and tb not in pot:
                    V, C = pot[ta]
                    pot[tb] = (V + A[i], C - b[i])
                    tree.add(i)
                    stack.append(tb)
                elif tb in pot and ta not in pot:
                    V, C = pot[tb]
                    pot[ta] = (V - A[i], C + b[i])
                    tree.add(i)
                    stack.append(ta)
    rows, rhs = [], []
    for i, (ta, tb, _, _) in enumerate(edges):
        if i in tree:
            continue
        Va, Ca = pot[ta]
        Vb, Cb = pot[tb]
        rows.append(Va - Vb + A[i])
        rhs.append(b[i] - Ca + Cb)
    if not rows:
        return np.zeros((0, A.shape[1]), dtype=np.int64), np.zeros(0, dtype=np.int64), len(pot), len(tree)
    return np.array(rows, dtype=np.int64), np.array(rhs, dtype=np.int64), len(pot), len(tree)


def system(pairs, start, ys, fails, kmode, Lcap):
    edges = class_edges(pairs, start, ys, fails)
    A, b = raw_rows(edges, ys, Lcap)
    info = {"comparisons": len(edges)}
    if kmode == "clock":
        A, b, nodes, ntree = eliminate_clocks(edges, A, b)
        info.update(clock_nodes=nodes, tree_edges=ntree, cycle_rows=len(b))
    return A, b, info


# ---------------------------------------------------------------- incremental solver
def min_L(A, b, p):
    """Smallest L (0..ncols) with b in span of the first L columns mod p, else None.
    Also returns rank at that L."""
    A = A % p
    b = b % p
    n, m = A.shape
    if n == 0 or not b.any():
        return 0, 0
    r = 0
    A = A.copy()
    b = b.copy()
    for col in range(m):
        if r < n:
            nz = np.flatnonzero(A[r:, col])
            if nz.size:
                piv = r + int(nz[0])
                if piv != r:
                    A[[r, piv]] = A[[piv, r]]
                    b[[r, piv]] = b[[piv, r]]
                inv = pow(int(A[r, col]), p - 2, p)
                A[r] = A[r] * inv % p
                b[r] = b[r] * inv % p
                f = A[r + 1:, col].copy()
                if f.any():
                    A[r + 1:] = (A[r + 1:] - np.outer(f, A[r])) % p
                    b[r + 1:] = (b[r + 1:] - f * b[r]) % p
                r += 1
        if not b[r:].any():
            return col + 1, r
    return None, r


def checks_at(A, b, p, L, rank):
    """Number of distinct nonzero rows at L minus rank (independent relations the data satisfy)."""
    if L is None:
        return None
    Ap = A[:, :L] % p
    bp = b % p
    rows = set()
    for i in range(Ap.shape[0]):
        if Ap[i].any() or bp[i]:
            rows.add((tuple(Ap[i].tolist()), int(bp[i])))
    return len(rows) - rank


def certificate(A, b, p):
    """For an inconsistent system (all columns): u with u.A = 0, u.b != 0 mod p."""
    A = A % p
    b = b % p
    n, m = A.shape
    T = np.eye(n, dtype=np.int64)
    A = A.copy(); b = b.copy()
    r = 0
    for col in range(m):
        if r >= n:
            break
        nz = np.flatnonzero(A[r:, col])
        if not nz.size:
            continue
        piv = r + int(nz[0])
        A[[r, piv]] = A[[piv, r]]; b[[r, piv]] = b[[piv, r]]; T[[r, piv]] = T[[piv, r]]
        inv = pow(int(A[r, col]), p - 2, p)
        A[r] = A[r] * inv % p; b[r] = b[r] * inv % p; T[r] = T[r] * inv % p
        f = A[:, col].copy(); f[r] = 0
        A = (A - np.outer(f, A[r])) % p
        b = (b - f * b[r]) % p
        T = (T - np.outer(f, T[r])) % p
        r += 1
    for i in range(r, n):
        if b[i]:
            return T[i]
    return None


# ---------------------------------------------------------------- independent route: explicit clock columns
def rank_mod(rows, p):
    """Pure-python rank of a list of int lists mod p (different code path from min_L)."""
    M = [[v % p for v in row] for row in rows]
    rank = 0
    ncol = len(M[0]) if M else 0
    for c in range(ncol):
        pr = None
        for i in range(rank, len(M)):
            if M[i][c]:
                pr = i
                break
        if pr is None:
            continue
        M[rank], M[pr] = M[pr], M[rank]
        inv = pow(M[rank][c], p - 2, p)
        M[rank] = [v * inv % p for v in M[rank]]
        for i in range(len(M)):
            if i != rank and M[i][c]:
                f = M[i][c]
                M[i] = [(vi - f * vr) % p for vi, vr in zip(M[i], M[rank])]
        rank += 1
    return rank


def consistent_explicit(pairs, start, ys, fails, kmode, L, p):
    """Build the full system with explicit k columns (clock mode) and h_1..h_L; compare ranks."""
    edges = class_edges(pairs, start, ys, fails)
    clocks = sorted({e[0] for e in edges} | {e[1] for e in edges}) if kmode == "clock" else []
    cidx = {t: i for i, t in enumerate(clocks)}
    rows, aug = [], []
    for ta, tb, pa, pb in edges:
        ya, yb = ys[pa], ys[pb]
        row = [0] * (len(clocks) + L)
        if kmode == "clock" and ta != tb:
            row[cidx[ta]] += 1
            row[cidx[tb]] -= 1
        for j in range(1, L + 1):
            va = ya[ta - j] if ta - j >= 0 else 0
            vb = yb[tb - j] if tb - j >= 0 else 0
            row[len(clocks) + j - 1] = va - vb
        rows.append(row)
        aug.append(row + [yb[tb] - ya[ta]])
    if not rows:
        return True
    if len(rows[0]) == 0:
        return all(r[-1] % p == 0 for r in aug)
    return rank_mod(rows, p) == rank_mod(aug, p)


def solve_cell(pairs, start, ys, fails, kmode, Lcap):
    try:
        A, b, info = system(pairs, start, ys, fails, kmode, Lcap)
    except ValueError as e:
        return {"status": str(e)}
    res = {"status": "ok", **info, "rows": int(A.shape[0])}
    Ls = {}
    for p in PRIMES:
        L, rk = min_L(A, b, p)
        Ls[p] = L
        res["minL_%d" % p] = L
        res["rank_%d" % p] = rk
        res["checks_%d" % p] = checks_at(A, b, p, L, rk)
    if Ls[2] is None or Ls[41] is None:
        res["minL"] = None
    else:
        res["minL"] = max(Ls[2], Ls[41])
    res["_A"], res["_b"] = A, b
    return res
