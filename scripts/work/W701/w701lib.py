"""W701 library: GAK-style deck with top hold, autokey on slot ranks, shared-primer counts.

Machine: deck B (slot -> card). At a payload symbol c, r = slot of c (r = 0 rejected), y = r - 1,
swap slots r and 0, then optionally rotate slots 1..82 left by r.
Autokey: y = x + k (sign +1) or y = x - k (sign -1) mod 82; k = primer for t < L, else x[t-L] / y[t-L] / x+y.
"""
import csv
import json
import numpy as np

P = 2147483647
S0 = 234899046
N = 83
M = 82  # modulus of y
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]


def shuffle(nswaps, seed=S0):
    deck = list(range(N))
    s = seed
    for i in range(82, 82 - nswaps, -1):
        s = 16807 * s % P
        j = (i * s + P // 2) // P
        deck[i], deck[j] = deck[j], deck[i]
    return deck, s


def load_messages(path):
    d = json.load(open(path))["messages"]
    return [list(d[n]["values"]) for n in NAMES]


def load_trigrams(path):
    out = {n: {} for n in NAMES}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            digits = row["digits_base5"]
            v = int(digits[0]) * 25 + int(digits[1]) * 5 + int(digits[2])
            out[row["message"]][int(row["index"])] = v
    return [[out[n][i] for i in range(len(out[n]))] for n in NAMES]


# ---------- frames ----------
FRAMES = {
    "F1": dict(start=1, swap_prev=True),   # c1.., swap c0 to slot 0 (per-panel deck)
    "F2": dict(start=3, swap_prev=True),   # c3.., swap 5 to slot 0 (common)
    "F3": dict(start=1, swap_prev=False),  # c1.., deck untouched (common held top)
}


def start_deck(B, msg, frame):
    f = FRAMES[frame]
    deck = list(B)
    if f["swap_prev"]:
        prev = msg[f["start"] - 1]
        r = deck.index(prev)
        deck[0], deck[r] = deck[r], deck[0]
    return deck


def payload(msg, frame):
    return msg[FRAMES[frame]["start"]:]


# ---------- y streams: implementation 1 (slot array) ----------
def y_stream(deck, cipher, rotate, n=N):
    """Return (ys, fail_index or None)."""
    deck = list(deck)
    pos = [0] * n
    for i, c in enumerate(deck):
        pos[c] = i
    ys = []
    m = n - 1
    for t, c in enumerate(cipher):
        r = pos[c]
        if r == 0:
            return ys, t
        ys.append(r - 1)
        a, b = deck[0], deck[r]
        deck[0], deck[r] = b, a
        pos[b], pos[a] = 0, r
        if rotate:
            k = r % m
            if k:
                tail = deck[1:]
                tail = tail[k:] + tail[:k]
                deck = [deck[0]] + tail
                for i in range(1, n):
                    pos[deck[i]] = i
    return ys, None


# ---------- y streams: implementation 2 (card -> position map only) ----------
def y_stream_inv(deck, cipher, rotate, n=N):
    where = {card: slot for slot, card in enumerate(deck)}
    top = deck[0]
    m = n - 1
    ys = []
    for t, c in enumerate(cipher):
        r = where[c]
        if r == 0:
            return ys, t
        ys.append(r - 1)
        where[top] = r
        where[c] = 0
        top = c
        if rotate:
            for card in where:
                q = where[card]
                if q >= 1:
                    where[card] = 1 + (q - 1 - r) % m
    return ys, None


# ---------- forward encoder (independent: card->position map) ----------
def encrypt(deck, xs, primer, sign, key, rotate, n=N):
    m = n - 1
    where = {card: slot for slot, card in enumerate(deck)}
    slot_card = {slot: card for card, slot in where.items()}
    L = len(primer)
    ys = []
    out = []
    for t, x in enumerate(xs):
        if t < L:
            k = primer[t]
        elif key == "KX":
            k = xs[t - L]
        elif key == "KY":
            k = ys[t - L]
        else:
            k = xs[t - L] + ys[t - L]
        y = (x + sign * k) % m
        ys.append(y)
        r = y + 1
        c = slot_card[r]
        top = slot_card[0]
        out.append(c)
        slot_card[0], slot_card[r] = c, top
        if rotate:
            tail = [slot_card[i] for i in range(1, n)]
            kk = r % m
            tail = tail[kk:] + tail[:kk]
            for i in range(1, n):
                slot_card[i] = tail[i - 1]
    return out


# ---------- decode with a known primer ----------
def decode(ys, primer, sign, key, m=M):
    L = len(primer)
    xs = []
    for t, y in enumerate(ys):
        if t < L:
            k = primer[t]
        elif key == "KX":
            k = xs[t - L]
        elif key == "KY":
            k = ys[t - L]
        else:
            k = xs[t - L] + ys[t - L]
        xs.append((y - sign * k) % m)
    return xs


# ---------- count method 1: numpy brute force over all primer values ----------
def chain_max(ystreams, L, sign, key, m=M):
    """maxx[j, p] = max x over every chain cell of residue j for primer value p (-1 if no cell)."""
    maxx = np.full((L, m), -1, dtype=np.int64)
    pv = np.arange(m, dtype=np.int64)[None, :]
    for Y in ystreams:
        Y = np.asarray(Y, dtype=np.int64)
        n = len(Y)
        prevx = None
        prevy = None
        for b0 in range(0, n, L):
            blk = Y[b0:b0 + L]
            w = len(blk)
            if b0 == 0:
                k = np.broadcast_to(pv, (w, m))
            elif key == "KX":
                k = prevx[:w]
            elif key == "KY":
                k = np.broadcast_to(prevy[:w, None], (w, m))
            else:
                k = prevx[:w] + prevy[:w, None]
            x = (blk[:, None] - sign * k) % m
            np.maximum(maxx[:w], x, out=maxx[:w])
            prevx = x
            prevy = blk
    return maxx


def counts_from_max(maxx, A):
    legal = (maxx < A).sum(axis=1)
    total = 1
    for v in legal.tolist():
        total *= int(v)
    return total, legal


def min_width(maxx):
    # smallest A with nonzero count = max over residues of (min over p of maxx) + 1
    return int(maxx.min(axis=1).max()) + 1


# ---------- count method 2: affine coefficients and 82-bit masks ----------
def affine_cells(ys, L, sign, key, m=M):
    """For one panel, list of (j, a, s) with x = a + s*p_j mod m."""
    cells = []
    coef = []  # (a, s) per t
    for t, y in enumerate(ys):
        if t < L:
            a, s = y, -sign  # x = y - sign*p
        else:
            a0, s0 = coef[t - L]
            if key == "KX":
                a, s = y - sign * a0, -sign * s0
            elif key == "KY":
                a, s = y - sign * ys[t - L], 0
            else:
                a, s = y - sign * (a0 + ys[t - L]), -sign * s0
        a %= m
        coef.append((a, s))
        cells.append((t % L, a, s, t))
    return cells


def mask_for(a, s, A, m=M):
    bits = 0
    for p in range(m):
        if (a + s * p) % m < A:
            bits |= 1 << p
    return bits


class MaskTable:
    def __init__(self, A, m=M):
        self.A = A
        self.m = m
        self.full = (1 << m) - 1
        self.tab = {s: [mask_for(a, s, A, m) for a in range(m)] for s in (-1, 0, 1)}


def count_affine(ystreams, L, sign, key, A, table=None, m=M, want_cert=False):
    table = table or MaskTable(A, m)
    masks = [table.full] * L
    cellmap = [[] for _ in range(L)] if want_cert else None
    for pi, ys in enumerate(ystreams):
        for j, a, s, t in affine_cells(ys, L, sign, key, m):
            masks[j] &= table.tab[s][a]
            if want_cert:
                cellmap[j].append((pi, t, a, s))
    total = 1
    for mk in masks:
        total *= bin(mk).count("1")
    cert = None
    if want_cert and total == 0:
        j = next(i for i, mk in enumerate(masks) if mk == 0)
        # greedy cover of all m primer values by excluded sets
        uncovered = table.full
        chosen = []
        cells = cellmap[j]
        while uncovered:
            best = max(cells, key=lambda c: bin(uncovered & ~table.tab[c[3]][c[2]] & table.full).count("1"))
            gain = uncovered & ~table.tab[best[3]][best[2]] & table.full
            assert gain
            chosen.append(best)
            uncovered &= ~gain
        cert = {"residue": j, "cells": [[c[0], c[1]] for c in chosen]}
    return total, masks, cert


def verify_cert(ystreams, L, sign, key, A, cert, m=M):
    """Independent: for every primer value of the residue, decode the chain directly and confirm that one of the
    certificate cells is out of range."""
    j = cert["residue"]
    cells = set((pi, t) for pi, t in cert["cells"])
    for p in range(m):
        hit = False
        for pi, ys in enumerate(ystreams):
            xs = {}
            for t in range(j, len(ys), L):
                if t < L:
                    k = p
                elif key == "KX":
                    k = xs[t - L]
                elif key == "KY":
                    k = ys[t - L]
                else:
                    k = xs[t - L] + ys[t - L]
                xs[t] = (ys[t] - sign * k) % m
                if (pi, t) in cells and xs[t] >= A:
                    hit = True
        if not hit:
            return False
    return True


# ---------- alphabets ----------
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
FI = EN + "ÅÄÖ"
ALPHAS = {
    "EN27_sp_first": " " + EN,
    "EN27_sp_last": EN + " ",
    "FI30_sp_first": " " + FI,
    "FI30_sp_last": FI + " ",
}


def normalize(text, letters):
    out = []
    prev_space = True
    for ch in text.upper():
        if ch in letters:
            out.append(ch)
            prev_space = False
        else:
            if not prev_space:
                out.append(" ")
            prev_space = True
    return "".join(out).strip()


SETTINGS = [(b, f, u, sg, k) for b in ("D9", "D") for f in ("F1", "F2", "F3") for u in (0, 1)
            for sg in (1, -1) for k in ("KX", "KY", "KXY")]


# ---------- count method 3 (fast, vectorized closed form; used for the null and cross-checked on the eyes) ----------
_PV = np.arange(M, dtype=np.int64)


def chain_max_fast(ystreams, L, sign, key, m=M):
    pv = np.arange(m, dtype=np.int64)
    maxx = np.full((L, m), -1, dtype=np.int64)
    for Y in ystreams:
        Y = np.asarray(Y, dtype=np.int64)
        n = len(Y)
        if n == 0:
            continue
        B = -(-n // L)
        pad = np.zeros(B * L, dtype=np.int64)
        pad[:n] = Y
        Yb = pad.reshape(B, L)
        valid = (np.arange(B * L) < n).reshape(B, L)
        q = np.arange(B)[:, None]
        if key == "KY":
            a = Yb.copy()
            a[1:] = Yb[1:] - sign * Yb[:-1]
            s = np.zeros((B, 1), dtype=np.int64)
            s[0] = -sign
        else:
            z = Yb.copy()
            if key == "KXY":
                z[1:] = Yb[1:] - sign * Yb[:-1]
            if sign == -1:
                a = np.cumsum(z, axis=0)
            else:
                alt = np.where(q % 2 == 0, 1, -1)
                a = alt * np.cumsum(alt * z, axis=0)
            s = (-sign) ** (q + 1)
        vals = (a[:, :, None] + s[:, :, None] * pv[None, None, :]) % m
        vals = np.where(valid[:, :, None], vals, -1)
        np.maximum(maxx, vals.max(axis=0), out=maxx)
    return maxx
