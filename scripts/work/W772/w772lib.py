"""W772 library: same-clock equal-input floor for per-clock keys that also read a short history.

Cipher rank y_t = T_t(x_t, h_t), T_t injective in x_t for each h. Equal (x_t, h_t) in two panels at one clock =>
equal y_t for EVERY table. F = number of eligible 'other' cells (W765 definition) with equal inputs; K = equal y
(trace ranks) under a random table pushed through the reader. Arms: d0, H1, Hb(m), G(c, kappa).
"""
import os
import random
import sys

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
os.environ.setdefault("W765_DATA", os.path.join(HERE, "data"))
import w765lib as L  # noqa: E402
import w721lib as W  # noqa: E402

EYES = L.load_eyes()
DK = L.decks()
CELLS = L.cells(EYES)
OTHER = [(p, q, c) for p, q, c, w in CELLS if not w]
assert len(OTHER) == 3514
LENS = [len(m) for m in EYES]
FD = [[L.first_diff(EYES[i], EYES[j]) if i != j else None for j in range(9)] for i in range(9)]
OP = np.array([o[0] for o in OTHER]); OQ = np.array([o[1] for o in OTHER]); OC = np.array([o[2] for o in OTHER])
CMAX = max(LENS)
LANGS = ("EN27", "FI30")
CS = (2, 3, 4, 6, 8, 12, 16, 24, 41, 83)
EYE_COUNTS = {"SD/D9": 51, "SD/D": 56, "M/D9/F2U0": 69, "M/D/F2U0": 69, "M/D9/F3U0": 69, "M/D/F3U0": 69,
              "M/D9/F2U1": 38, "M/D/F2U1": 44, "M/D9/F3U1": 40, "M/D/F3U1": 46, "RF": 67}


def count_eq(A):
    """A: (9, CMAX) int array (-1 where absent). Count equal entries over OTHER cells."""
    return int((A[OP, OC] == A[OQ, OC]).sum())


def count_eq2(A, H):
    return int(((A[OP, OC] == A[OQ, OC]) & (H[OP, OC] == H[OQ, OC])).sum())


# ------------------------------------------------------------------ letters
def letters(rng, lang, start):
    """Nine letter rows (9, CMAX) from W765's plant_letters; -1 where absent. Checks the eyes' first differences."""
    for _ in range(50):
        panels = L.plant_letters(rng, lang, EYES, start)
        X = np.full((9, CMAX), -1, dtype=np.int64)
        for p in range(9):
            for c in range(start, LENS[p]):
                X[p, c] = panels[p][c][0]
        ok = True
        for i in range(9):
            for j in range(i + 1, 9):
                n = min(LENS[i], LENS[j])
                d = next((c for c in range(start, n) if X[i, c] != X[j, c]), None)
                if d != FD[i][j]:
                    ok = False
        if ok:
            return X
        letters.rejected += 1
    raise RuntimeError("plant tree")


letters.rejected = 0


def hist_letters(X, start, arm, rng, A):
    """History ids (9, CMAX) for letter-only arms. arm = 'd0', 'H1', ('Hb', m). Returns H, and bits if Hb."""
    H = np.full((9, CMAX), -1, dtype=np.int64)
    if arm == "d0":
        for p in range(9):
            H[p, start:LENS[p]] = 0
        return H, None
    if arm == "H1":
        for p in range(9):
            H[p, start] = A  # sentinel
            H[p, start + 1:LENS[p]] = X[p, start:LENS[p] - 1]
        return H, None
    m = arm[1]
    bits = [rng.randrange(2) for _ in range(A)]
    for p in range(9):
        for c in range(start, LENS[p]):
            k = min(m, c - start)
            v = 1  # leading 1 marks the history length (W725 ids)
            for j in range(k, 0, -1):  # oldest first
                v = 2 * v + bits[X[p, c - j]]
            H[p, c] = v
    return H, bits


def random_tables_y(rng, X, H, start, A, nr=82):
    """y = T[(c, h)][x], T a random injection of A letters into nr ranks, one per (clock, history) key."""
    Y = np.full((9, CMAX), -1, dtype=np.int64)
    tabs = {}
    for p in range(9):
        for c in range(start, LENS[p]):
            key = (c, int(H[p, c]))
            t = tabs.get(key)
            if t is None:
                t = tabs[key] = rng.sample(range(nr), A)
            Y[p, c] = t[X[p, c]]
    return Y


# ------------------------------------------------------------------ class functions
def kappa_random(rng, c):
    g = list(range(83))
    rng.shuffle(g)
    k = [0] * 83
    for i, v in enumerate(g):
        k[v] = i % c
    return k


def kappa_mod(B, c):
    pos = L.inv(B)
    return [pos[g] % c for g in range(83)]


def kappa_block(B, c):
    pos = L.inv(B)
    return [pos[g] * c // 83 for g in range(83)]


# ------------------------------------------------------------------ G encoders (reader-specific)
class Tables:
    def __init__(self, rng, A, nr=82):
        self.rng, self.A, self.nr, self.t = rng, A, nr, {}

    def __call__(self, c, k):
        t = self.t.get((c, k))
        if t is None:
            t = self.t[(c, k)] = self.rng.sample(range(self.nr), self.A)
        return t


def heads(start):
    return [EYES[p][:1] if start == 1 else EYES[p][:3] for p in range(9)]


def enc_G_sd(B, X, start, kap, tabs):
    pos = L.inv(B)
    Y = np.full((9, CMAX), -1, dtype=np.int64)
    Hk = np.full((9, CMAX), -1, dtype=np.int64)
    msgs = []
    for p in range(9):
        msg = list(heads(start)[p])
        prev = B[0] if start == 1 else msg[2]
        for c in range(start, LENS[p]):
            k = kap[prev]
            y = tabs(c, k)[X[p, c]]
            g = B[y] if y < pos[prev] else B[y + 1]
            Y[p, c], Hk[p, c] = y, k
            msg.append(g)
            prev = g
        msgs.append(msg)
    return Y, Hk, msgs


def enc_G_m(B, X, start, frame, kap, tabs):
    rotate = frame.endswith("U1")
    Y = np.full((9, CMAX), -1, dtype=np.int64)
    Hk = np.full((9, CMAX), -1, dtype=np.int64)
    msgs = []
    for p in range(9):
        msg = list(heads(start)[p])
        slot = list(B)
        if frame.startswith("F2"):
            r = slot.index(msg[2])
            slot[0], slot[r] = slot[r], slot[0]
        for c in range(start, LENS[p]):
            k = kap[slot[0]]
            y = tabs(c, k)[X[p, c]]
            r = y + 1
            g = slot[r]
            slot[0], slot[r] = g, slot[0]
            if rotate:
                kk = r % 82
                if kk:
                    tail = slot[1:]
                    slot = [slot[0]] + tail[kk:] + tail[:kk]
            Y[p, c], Hk[p, c] = y, k
            msg.append(g)
        msgs.append(msg)
    return Y, Hk, msgs


def enc_G_rf(X, kap, tabs):
    """Reader-free, frame c3: glyph = T[(c, kappa(prev glyph))][x] in 0..82; prev of c3 is c2 = 5."""
    start = 3
    Y = np.full((9, CMAX), -1, dtype=np.int64)
    Hk = np.full((9, CMAX), -1, dtype=np.int64)
    for p in range(9):
        prev = EYES[p][2]
        for c in range(start, LENS[p]):
            k = kap[prev]
            g = tabs(c, k)[X[p, c]]
            Y[p, c], Hk[p, c] = g, k
            prev = g
    return Y, Hk


def check_reads(B, Y, msgs, start, reader):
    """Independent re-read of encoded glyphs with W721's readers; must give back Y."""
    for p in range(9):
        if reader == "SD":
            ys, f = W.y_sd(B, msgs[p], start)
        else:
            ys, f = W.y_machine(B, msgs[p], reader)
        assert f is None and ys == [int(v) for v in Y[p, start:LENS[p]]], (reader, p)
        assert all(a != b for a, b in zip(msgs[p][1:], msgs[p][2:]))


# ------------------------------------------------------------------ nulls
def n3_packet(rng):
    """Uniform glyphs, no adjacent doubles, the eyes' opening tree and copy runs; c0 and c1-c2 kept."""
    forced = [dict() for _ in range(9)]
    out = []
    for j in range(9):
        par = None if j == 0 else max(range(j), key=lambda i: (FD[i][j], -i))
        fp = None if par is None else FD[par][j]
        cp = {}
        for cpn, src, ranges in L.COPY_RUNS:
            if cpn == j:
                for a, b in ranges:
                    for c in range(a, b + 1):
                        cp[c] = out[src][c]
        m = list(EYES[j][:3])
        for c in range(3, LENS[j]):
            if par is not None and c < fp:
                g = out[par][c]
            elif c in cp:
                g = cp[c]
            else:
                bad = {m[-1]}
                if c + 1 in cp:
                    bad.add(cp[c + 1])
                if par is not None and c == fp:
                    bad |= {out[i][c] for i in range(j) if FD[i][j] == fp}
                g = rng.randrange(83)
                while g in bad:
                    g = rng.randrange(83)
            m.append(g)
        out.append(m)
    for i in range(9):
        assert all(a != b for a, b in zip(out[i][1:], out[i][2:]))
        for j in range(i + 1, 9):
            assert L.first_diff(out[i], out[j]) == FD[i][j]
    return out


def relabelled(rng, msgs):
    perm = list(range(83))
    rng.shuffle(perm)
    return [[m[0]] + [perm[g] for g in m[1:]] for m in msgs]


def random_deck(rng, B):
    h = list(B[:74])
    rng.shuffle(h)
    return h + list(B[74:])


# ------------------------------------------------------------------ reader counts of a glyph packet
def reader_counts(msgs, decks=None):
    decks = decks or DK
    out = {}
    G = np.full((9, CMAX), -1, dtype=np.int64)
    for p in range(9):
        G[p, :len(msgs[p])] = msgs[p]
    out["RF"] = count_eq(G)
    for dn in ("D9", "D"):
        B = decks[dn]
        R = np.full((9, CMAX), -1, dtype=np.int64)
        pos = L.inv(B)
        for p in range(9):
            for c in range(3, len(msgs[p])):
                g, pr = msgs[p][c], msgs[p][c - 1]
                R[p, c] = pos[g] - (1 if pos[pr] < pos[g] else 0)
        out["SD/" + dn] = count_eq(R)
        for fr in ("F2U0", "F2U1", "F3U0", "F3U1"):
            st = 3 if fr.startswith("F2") else 1
            R = np.full((9, CMAX), -2, dtype=np.int64)
            fail = False
            for p in range(9):
                ys, f = W.y_machine(B, msgs[p], fr)
                if f is not None:
                    fail = True
                    break
                R[p, st:st + len(ys)] = ys
            out["M/%s/%s" % (dn, fr)] = None if fail else count_eq(R)
    return out


def pct(vals, qs=(0.1, 5, 50, 95, 99)):
    a = np.asarray(vals, dtype=float)
    return {str(q): round(float(np.percentile(a, q)), 2) for q in qs} | {"min": int(a.min()), "max": int(a.max()),
                                                                        "mean": round(float(a.mean()), 2), "n": len(a)}
