"""W755: W744's history table with merged rows: the row is a summary of the preceding d letters.

Family G_{d,S}: z_t = T_{S(w)}(x_t), w = (x_{t-d}..x_{t-1}) sentinel-padded, T_s an independent uniform injection
alphabet -> 0..81 per distinct summary value s; y_t = M_t(z_t), mask common to all panels at clock t; glyph = SD rank.
Summaries: VC (class sequence), VC2 (class sequence, newest two exact), SUF (exact suffix after the last space in the
window, whole window if none), L2D (newest two exact + distance to the last space, d+1 if none).
Repeat screen on equal triples of consecutive inputs (S, x) at unequal clocks; fork cost = W744's union/forbid bound.
"""
import os
import sys
from pathlib import Path

import numpy as np

HERE = Path(__file__).resolve().parent
for cand in (HERE / "in",):
    if cand.exists():
        os.environ.setdefault("W720_IN", str(cand))
for p in (HERE.parent / "W744", HERE / "W744", HERE.parent / "W735", HERE / "W735", HERE.parent / "W720",
          HERE / "W720"):
    if p.exists():
        sys.path.insert(0, str(p))
import w744lib as X  # noqa: E402
W, L = X.W, X.L

RULES = ("VC", "VC2", "SUF", "L2D")
DEPTHS = (4, 6, 8, 12)
VOWELS = {"EN27": "AEIOU", "FI30": "AEIOUYÅÄÖ"}


def lang_params(lang):
    alpha = L.ALPHA[lang]
    A = len(alpha)
    vow = {alpha.index(c) for c in VOWELS[lang]}
    return A, vow


def class_table(A, vow):
    """0 consonant, 1 vowel, 2 space (code A-1), 3 sentinel (code A)."""
    t = np.zeros(A + 1, np.int64)
    for v in vow:
        t[v] = 1
    t[A - 1] = 2
    t[A] = 3
    return t


# ------------------------------------------------------------------ scalar reference
def scalar_summary(rule, xs, t, d, A, vow):
    w = [A if t - d + i < 0 else xs[t - d + i] for i in range(d)]
    sp = A - 1

    def cls(c):
        return "#" if c == A else ("S" if c == sp else ("V" if c in vow else "C"))
    if rule == "VC":
        return tuple(cls(c) for c in w)
    if rule == "VC2":
        return tuple(cls(c) for c in w[:d - 2]) + (w[d - 2], w[d - 1])
    last = max([i for i in range(d) if w[i] == sp], default=None)
    if rule == "SUF":
        return tuple(w) if last is None else tuple(w[last + 1:])
    if rule == "L2D":
        delta = d + 1 if last is None else d - last
        return (w[d - 2], w[d - 1], delta)
    raise ValueError(rule)


def scalar_inputs(rule, xs, d, A, vow):
    return [(scalar_summary(rule, xs, t, d, A, vow), xs[t]) for t in range(len(xs))]


# ------------------------------------------------------------------ vectorised raw summary codes
def raw_summary(rule, panel, d, A, vow):
    """panel (npk, n) letter codes -> (npk, n) int64 raw summary code (bijective with scalar_summary per rule/d)."""
    panel = np.asarray(panel, np.int64)
    npk, n = panel.shape
    pad = np.concatenate([np.full((npk, d), A, np.int64), panel], 1)
    cl = class_table(A, vow)[pad]
    sp = A - 1
    raw = np.zeros((npk, n), np.int64)
    if rule == "VC":
        for i in range(d):
            raw = raw * 4 + cl[:, i:i + n]
        return raw
    if rule == "VC2":
        for i in range(d - 2):
            raw = raw * 4 + cl[:, i:i + n]
        raw = (raw * (A + 1) + pad[:, d - 2:d - 2 + n]) * (A + 1) + pad[:, d - 1:d - 1 + n]
        return raw
    last = np.full((npk, n), -1, np.int64)
    for i in range(d):
        last = np.where(pad[:, i:i + n] == sp, i, last)
    if rule == "SUF":
        assert (A + 1) ** d < 2 ** 62
        for i in range(d):
            v = np.where(i <= last, sp, pad[:, i:i + n])
            raw = raw * (A + 1) + v
        return raw
    if rule == "L2D":
        delta = np.where(last < 0, d + 1, d - last)
        return (pad[:, d - 2:d - 2 + n] * (A + 1) + pad[:, d - 1:d - 1 + n]) * (d + 2) + delta
    raise ValueError(rule)


def dense(arrs):
    """Map a list of int64 arrays jointly to dense ids. Returns (list of arrays, number of ids)."""
    flat = np.concatenate([a.ravel() for a in arrs])
    u, inv = np.unique(flat, return_inverse=True)
    out, k = [], 0
    for a in arrs:
        out.append(inv[k:k + a.size].reshape(a.shape).astype(np.int64))
        k += a.size
    return out, len(u)


def input_codes(rule, panels, d, A, vow):
    """Per panel (npk, L_p) input code = dense summary id * (A+1) + x (row = code // (A+1))."""
    raws = [raw_summary(rule, p, d, A, vow) for p in panels]
    ids, _ = dense(raws)
    return [i * (A + 1) + np.asarray(p, np.int64) for i, p in zip(ids, panels)]


def comp_codes(codes, comps):
    a = np.stack([codes[p][:, t] for p, q, t in comps], 1)
    b = np.stack([codes[q][:, t] for p, q, t in comps], 1)
    return a, b


def _row_pairs(keys):
    S = np.sort(keys, 1)
    M = S.shape[1]
    new = np.ones_like(S, bool)
    new[:, 1:] = S[:, 1:] != S[:, :-1]
    ar = np.arange(M, dtype=np.int64)[None, :]
    start = np.maximum.accumulate(np.where(new, ar, 0), axis=1)
    return (ar - start).sum(1)


def triple_repeats(codes):
    """R per packet: unordered pairs of triple starts at unequal clocks with equal consecutive input triples."""
    ids, N = dense(codes)
    pairs = [i[:, :-1] * N + i[:, 1:] for i in ids]
    pids, NP = dense(pairs)
    trip, clocks = [], []
    for i, pi in zip(ids, pids):
        m = i.shape[1] - 2
        if m <= 0:
            continue
        trip.append(pi[:, :m] * N + i[:, 2:2 + m])
        clocks.append(np.broadcast_to(np.arange(m, dtype=np.int64), (i.shape[0], m)))
    Cc = np.concatenate(trip, 1)
    Tt = np.concatenate(clocks, 1)
    assert NP * N * 256 < 2 ** 62 and Tt.max() < 256
    return _row_pairs(Cc) - _row_pairs(Cc * 256 + Tt)


def triple_repeats_scalar(seqs):
    """Independent: seqs = list of per-panel lists of hashable inputs; explicit sorted tuples."""
    return X.repeat_count_sorted(seqs, 3)


# ------------------------------------------------------------------ forward encryption (plants)
_REAL = []


def encrypt_packet(rule, panels_k, d, A, vow, table, F, B, start):
    wires, zs, ins = [], [], []
    if not _REAL:
        _REAL.append(L.load_wires())
    real = _REAL[0]
    fp = W.first_prev(B, start)
    for p, xs in enumerate(panels_k):
        inp = scalar_inputs(rule, xs, d, A, vow)
        z = [table.z(s, x) for s, x in inp]
        ys = [int(F[t][v]) for t, v in enumerate(z)]
        g = W.sd_encode(B, ys, fp)
        wires.append(list(real[p][:start]) + g)
        zs.append(z)
        ins.append(inp)
    return wires, zs, ins


def scalar_comp_codes(rule, panels_k, d, A, vow, comps):
    """Codes built from scalar summaries with per-packet ids (independent of the vectorised codes)."""
    ins = {p: scalar_inputs(rule, panels_k[p], d, A, vow) for p in {c[0] for c in comps} | {c[1] for c in comps}}
    ids = {}
    av, bv = [], []
    for p, q, t in comps:
        for r, lst in ((p, av), (q, bv)):
            s, x = ins[r][t]
            if s not in ids:
                ids[s] = len(ids)
            lst.append(ids[s] * (A + 1) + x)
    return av, bv
