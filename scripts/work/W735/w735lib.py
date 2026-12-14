"""W735: repeated plaintext windows under a fresh generator shuffle at every position.

Family G_d: z_t = T(x_{t-d..t}) (secret, injective in x_t), y_t = M_t(z_t) (known mask, same at clock t in every
panel), glyph_t = entry y_t of B with the preceding glyph removed (stable deletion, SD).
Forced: equal (d+3)-letter windows at unequal clocks -> equal unmasked triples z at unequal clocks.
"""
import os
import random
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
os.environ.setdefault("W720_IN", str(HERE / "in"))
sys.path.insert(0, str(HERE.parent / "W720"))  # repository layout: scripts/work/W720/w720lib.py
sys.path.insert(0, str(HERE))  # local copy, if any
import w720lib as L  # noqa: E402  (W720's loader, deal, rows, normalize_text, control_decks)

P, G, HALF = L.P, L.G, L.HALF
NL = 82
STOPS = (("s9", L.STOP9), ("s82", L.STOP82), ("single", L.SINGLE))
TYPES = ("W", "I", "C", "CI")
FRAMES = [(b, st) for b in ("D9", "D") for st in (1, 3)]  # (deck, payload start)
PANELS = L.PANELS
RUNS = {  # aligned rejoin runs, wire positions (first panel, partner, start, length)
    "E1W1": [(0, 1, 29, 4), (0, 1, 37, 13)],
    "E4E5": [(6, 8, 25, 3), (6, 8, 29, 3), (6, 8, 38, 3)],
}
OPEN = [(0, (1, 2), 24), (6, (7, 8), 20)]  # first panel, partners, shared wire positions c1..cN


# ------------------------------------------------------------------ masks
def shuffles(stop, n):
    """Primary: n successive fresh identity(82) shuffles, 81 draws each, from state stop."""
    s = stop
    out = np.empty((n, NL), np.int64)
    for k in range(n):
        r = list(range(NL))
        for i in range(NL - 1, 0, -1):
            s = G * s % P
            j = (i * s + HALF) // P
            r[i], r[j] = r[j], r[i]
        out[k] = r
    return out


def shuffles_independent(stop, n):
    """Independent: state of draw number k (1-based) is 16807^k * stop mod p (jump-ahead), swap list built first."""
    out = np.empty((n, NL), np.int64)
    k = 0
    for row in range(n):
        swaps = []
        for i in range(NL - 1, 0, -1):
            k += 1
            st = pow(G, k, P) * stop % P
            swaps.append((i, ((i + 1) - 1) * st // P + (1 if (((i + 1) - 1) * st % P) >= P - HALF else 0)))
        r = np.arange(NL)
        for i, j in swaps:
            r[[i, j]] = r[[j, i]]
        out[row] = r
    return out


def inv_rows(M):
    out = np.empty_like(M)
    idx = np.arange(M.shape[1])
    for t in range(M.shape[0]):
        out[t, M[t]] = idx
    return out


def maps(stop, n):
    """Forward masks y = F[t][z] for the four types. Returns dict type -> (F, Finv) with z = Finv[t][y]."""
    Q = shuffles(stop, n)
    Qi = inv_rows(Q)
    C = np.empty_like(Q)
    C[0] = Q[0]
    for t in range(1, n):
        C[t] = Q[t][C[t - 1]]  # (Q_t o C_{t-1})[z] = Q_t[C_{t-1}[z]]
    Ci = inv_rows(C)
    return {"W": (Q, Qi), "I": (Qi, Q), "C": (C, Ci), "CI": (Ci, C)}


def all_maps(n):
    out = {}
    for sname, stop in STOPS:
        for typ, fm in maps(stop, n).items():
            out[f"{sname}/{typ}"] = fm
    ident = np.tile(np.arange(NL), (n, 1))
    out["U"] = (ident, ident)
    return out


# ------------------------------------------------------------------ SD trace / encoder
def first_prev(B, start):
    return B[0] if start == 1 else 5


def sd_trace(B, payload, fp):
    pos = {c: k for k, c in enumerate(B)}
    out, prev = [], fp
    for g in payload:
        assert g != prev
        out.append(pos[g] - (1 if pos[prev] < pos[g] else 0))
        prev = g
    return out


def sd_encode(B, ys, fp):
    out, prev = [], fp
    for y in ys:
        lst = [c for c in B if c != prev]
        g = lst[y]
        out.append(g)
        prev = g
    return out


def unmask(ys, Finv):
    ys = np.asarray(ys, np.int64)
    return Finv[np.arange(len(ys)), ys]


# ------------------------------------------------------------------ pair counts at unequal clocks
def pair_counts(panels, k, base):
    """panels: list of int arrays shape (n, L_p). Count unordered pairs of k-window starts at unequal clocks with equal
    windows, per packet (row). Indexed version (sorted composite keys)."""
    codes, clocks = [], []
    for a in panels:
        a = np.asarray(a, np.int64)
        m = a.shape[1] - k + 1
        if m <= 0:
            continue
        c = np.zeros((a.shape[0], m), np.int64)
        for i in range(k):
            c = c * base + a[:, i:i + m]
        codes.append(c)
        clocks.append(np.broadcast_to(np.arange(m, dtype=np.int64), c.shape))
    Cc = np.concatenate(codes, 1)
    Tt = np.concatenate(clocks, 1)
    n = Cc.shape[0]
    big = base ** k
    pk = np.repeat(np.arange(n, dtype=np.int64), Cc.shape[1])
    key1 = pk * big + Cc.ravel()
    u, cnt = np.unique(key1, return_counts=True)
    tot = np.bincount(u // big, weights=cnt * (cnt - 1) // 2, minlength=n)
    key2 = key1 * 256 + Tt.ravel()
    u2, cnt2 = np.unique(key2, return_counts=True)
    same = np.bincount((u2 // 256) // big, weights=cnt2 * (cnt2 - 1) // 2, minlength=n)
    return np.rint(tot - same).astype(np.int64)


def pair_count_direct(seqs, k):
    """Direct all-pairs comparison for one packet (list of 1-D sequences)."""
    W = []
    for p, s in enumerate(seqs):
        for t in range(len(s) - k + 1):
            W.append((t, tuple(s[t:t + k])))
    n = 0
    for i in range(len(W)):
        ti, wi = W[i]
        for j in range(i + 1, len(W)):
            if W[j][0] != ti and W[j][1] == wi:
                n += 1
    return n


def pair_set(seqs, k):
    """Set of unordered pairs ((p,t),(q,u)) at unequal clocks with equal k-windows."""
    groups = {}
    for p, s in enumerate(seqs):
        for t in range(len(s) - k + 1):
            groups.setdefault(tuple(s[t:t + k]), []).append((p, t))
    out = set()
    for lst in groups.values():
        for i in range(len(lst)):
            for j in range(i + 1, len(lst)):
                if lst[i][1] != lst[j][1]:
                    out.add((lst[i], lst[j]) if lst[i] < lst[j] else (lst[j], lst[i]))
    return out


# ------------------------------------------------------------------ plaintext packets
def book_codes(lang):
    text = L.book(lang)
    alpha = L.ALPHA[lang]
    idx = {c: i for i, c in enumerate(alpha)}
    return np.array([idx[c] for c in text], np.int64), alpha


def sample_offsets(rng, nbook, lengths, npk):
    return np.array([[rng.randrange(nbook - Lp + 1) for Lp in lengths] for _ in range(npk)], np.int64)


def build_law(codes, offs, lengths, start, law, d=0):
    """Return list of 9 arrays (npk, L_p) of letter codes under source law L1/L2/L3."""
    panels = [codes[offs[:, p][:, None] + np.arange(lengths[p])[None, :]] for p in range(9)]
    if law in ("L2", "L3"):
        for src, parts, n in OPEN:
            m = n - (start - 1)  # c1..cN -> clocks 0..N-start
            for q in parts:
                panels[q][:, :m] = panels[src][:, :m]
    if law == "L3":
        for runs in RUNS.values():
            for src, dst, a, ln in runs:
                lo = max(a + 1 - d, start) - start
                hi = a + ln - 1 - start  # inclusive clock
                if hi >= lo:
                    panels[dst][:, lo:hi + 1] = panels[src][:, lo:hi + 1]
    return panels


def eye_lengths(wires, start):
    return [len(w) - start for w in wires]
