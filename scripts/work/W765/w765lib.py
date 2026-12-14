"""W765 library: same-clock equal SD ranks (per-clock key family C_t) on the deal.

Family C_t: letter x at payload clock t -> SD rank y = f_t(x) (injection, any source, shared by all panels);
glyph = entry y of deck B with the preceding glyph removed (stable deletion). Same letter at the same clock
=> equal SD rank. Equal rank + unequal glyphs => glyphs are B[y], B[y+1] with straddling predecessors.
"""
import csv
import json
import os
import random
import unicodedata

import numpy as np

P = 2147483647
S0 = 234899046
N = 83
NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("W765_DATA", HERE)

# near-copy windows (raw c, inclusive), panel pairs (p<q)
WINDOWS = {(0, 1): (25, 55), (6, 8): (21, 42), (6, 7): (21, 42), (7, 8): (21, 42)}
# copy runs used in the plants: (copier, source, ranges)
COPY_RUNS = [(1, 0, [(29, 32), (37, 49)]), (8, 6, [(25, 27), (29, 31), (38, 40)])]


# ------------------------------------------------------------------ data
def load_eyes():
    d = json.load(open(os.path.join(DATA, "messages.json")))["messages"]
    msgs = [list(d[n]["values"]) for n in NAMES]
    # independent reconstruction from base-five digits
    rec = {n: {} for n in NAMES}
    with open(os.path.join(DATA, "trigrams.csv"), newline="") as f:
        for row in csv.DictReader(f):
            dg = row["digits_base5"]
            v = int(dg[0]) * 25 + int(dg[1]) * 5 + int(dg[2])
            assert v == int(row["value"])
            rec[row["message"]][int(row["index"])] = v
    for n, m in zip(NAMES, msgs):
        assert [rec[n][i] for i in range(len(rec[n]))] == m, n
    for m in msgs:
        assert all(0 <= v <= 82 for v in m)
        assert all(m[i] != m[i + 1] for i in range(len(m) - 1))
    return msgs


def shuffle(nswaps, seed=S0):
    deck = list(range(N))
    s = seed
    for i in range(82, 82 - nswaps, -1):
        s = 16807 * s % P
        j = ((i + 1 - 1) * s + P // 2) // P  # R(i+1) = floor((i*s + floor(p/2))/p)
        deck[i], deck[j] = deck[j], deck[i]
    return deck, s


def decks():
    d9, s9 = shuffle(9)
    d, s = shuffle(82)
    assert s9 == 1465118639 and s == 278659395
    ref = json.load(open(os.path.join(DATA, "deck.json")))
    assert ref["deck"] == d and ref["state_after_shuffle"] == s
    assert d[74:] == [50, 80, 36, 76, 63, 34, 27, 77, 33] == d9[74:] == ref["c0_by_id"]
    return {"D9": d9, "D": d}


# ------------------------------------------------------------------ ranks
def prev_of(B, msg, c):
    """Predecessor used for the SD rank at raw position c (frame c1: B[0] at c1; frame c3 starts at c3 with c2)."""
    return B[0] if c == 1 else msg[c - 1]


def ranks_explicit(B, msg, start):
    """Explicit list deletion (independent implementation)."""
    out = {}
    for c in range(start, len(msg)):
        prev = prev_of(B, msg, c)
        lst = [card for card in B if card != prev]
        out[c] = lst.index(msg[c])
    return out


def ranks_pos(B, msg, start):
    pos = [0] * N
    for i, v in enumerate(B):
        pos[v] = i
    out = {}
    for c in range(start, len(msg)):
        g, pr = msg[c], prev_of(B, msg, c)
        out[c] = pos[g] - (1 if pos[pr] < pos[g] else 0)
    return out


# ------------------------------------------------------------------ cells
def first_diff(a, b):
    for c in range(1, min(len(a), len(b))):
        if a[c] != b[c]:
            return c
    return None


def cells(msgs):
    """Cells (p, q, c): both panels have c, not identical from c1 through c. Returns list with window flag."""
    out = []
    for p in range(9):
        for q in range(p + 1, 9):
            f = first_diff(msgs[p], msgs[q])
            if f is None:
                continue
            w = WINDOWS.get((p, q))
            for c in range(f, min(len(msgs[p]), len(msgs[q]))):
                inwin = w is not None and w[0] <= c <= w[1]
                out.append((p, q, c, inwin))
    return out


class Packet:
    """Flat arrays for vectorised rank computation at c >= 3 (all cells have c >= 3)."""

    def __init__(self, msgs):
        self.msgs = msgs
        self.cells = cells(msgs)
        assert all(c >= 3 for _, _, c, _ in self.cells), "cell before c3"
        self.flat = {}
        G, PR = [], []
        for p, m in enumerate(msgs):
            for c in range(3, len(m)):
                self.flat[(p, c)] = len(G)
                G.append(m[c])
                PR.append(m[c - 1])
        self.G = np.array(G, dtype=np.int64)
        self.PR = np.array(PR, dtype=np.int64)
        self.fi = np.array([self.flat[(p, c)] for p, q, c, w in self.cells], dtype=np.int64)
        self.fj = np.array([self.flat[(q, c)] for p, q, c, w in self.cells], dtype=np.int64)
        self.win = np.array([w for *_, w in self.cells], dtype=bool)
        self.gneq = self.G[self.fi] != self.G[self.fj]

    def stats_many(self, posM):
        """posM: (n, 83) inverse permutations. Returns dict of arrays per cell set."""
        pg = posM[:, self.G]
        R = pg - (posM[:, self.PR] < pg)
        eq = R[:, self.fi] == R[:, self.fj]
        X = eq & self.gneq[None, :]
        out = {}
        for name, m in (("other", ~self.win), ("window", self.win), ("all", np.ones_like(self.win))):
            out[name] = {
                "K_glyph": int((~self.gneq[m]).sum()),
                "K_rank": eq[:, m].sum(1),
                "X": X[:, m].sum(1),
                "n_cells": int(m.sum()),
            }
        return out


def inv(B):
    pos = [0] * N
    for i, v in enumerate(B):
        pos[v] = i
    return pos


def stats_one(B, msgs, start, check_explicit=True):
    """Scalar statistics with explicit-list ranks; asserts X pairs are straddling neighbours."""
    R = [ranks_explicit(B, m, start) for m in msgs] if check_explicit else [ranks_pos(B, m, start) for m in msgs]
    pos = inv(B)
    res = {k: {"K_glyph": 0, "K_rank": 0, "X": 0, "n_cells": 0, "x_cells": []} for k in ("other", "window", "all")}
    classes = {}
    for p, q, c, w in cells(msgs):
        gp, gq = msgs[p][c], msgs[q][c]
        yp, yq = R[p][c], R[q][c]
        for k in (("window" if w else "other"), "all"):
            r = res[k]
            r["n_cells"] += 1
            r["K_glyph"] += gp == gq
            if yp == yq:
                r["K_rank"] += 1
                if gp != gq:
                    r["X"] += 1
                    r["x_cells"].append((SHORT[p], SHORT[q], c))
                    y = yp
                    assert {gp, gq} == {B[y], B[y + 1]}, (p, q, c)
                    a, b = msgs[p][c - 1] if c > 1 else B[0], msgs[q][c - 1] if c > 1 else B[0]
                    # glyph B[y] needs pos(prev) > y, glyph B[y+1] needs pos(prev) <= y
                    sa, sb = pos[a] > y, pos[b] > y
                    assert sa != sb, (p, q, c)
    return res, R


def class_hist(R, msgs, eligible_pairs_by_c):
    """Sizes of multi-panel equal-rank classes at one clock containing at least one eligible pair."""
    hist = {}
    maxlen = max(len(m) for m in msgs)
    for c in range(3, maxlen):
        groups = {}
        for p in range(9):
            if c < len(msgs[p]):
                groups.setdefault(R[p][c], []).append(p)
        for y, ps in groups.items():
            if len(ps) < 2:
                continue
            if any((a, b) in eligible_pairs_by_c.get(c, set()) for i, a in enumerate(ps) for b in ps[i + 1:]):
                hist[len(ps)] = hist.get(len(ps), 0) + 1
    return hist


def eligible_by_c(msgs):
    out = {}
    for p, q, c, w in cells(msgs):
        out.setdefault(c, set()).add((p, q))
    return out


# ------------------------------------------------------------------ text
ALPHA = {"EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "}


def normalize_text(text, alphabet):
    text = unicodedata.normalize("NFC", text).upper()
    out, space = [], True
    for ch in text:
        if ch in alphabet and ch != " ":
            out.append(ch)
            space = False
        elif not space:
            out.append(" ")
            space = True
    return "".join(out).strip()


_BOOK = {}


def book(lang):
    if lang not in _BOOK:
        fn = "kal_en.txt" if lang == "EN27" else "kal_fi.txt"
        t = normalize_text(open(os.path.join(DATA, fn), encoding="utf-8").read(), ALPHA[lang])
        a = ALPHA[lang]
        _BOOK[lang] = [a.index(ch) for ch in t]
    return _BOOK[lang]


# ------------------------------------------------------------------ encoding
def enc_glyph(B, pos, prev, y):
    p = pos[prev]
    return B[y] if y < p else B[y + 1]


def per_clock_tables(rng, A, h, T):
    """For each clock: list per letter of its ranks. h in {1,2,3,'all'}."""
    tabs = []
    for _ in range(T):
        perm = list(range(82))
        rng.shuffle(perm)
        if h == "all":
            counts = [2] * A
            extra = 82 - 2 * A
            for i in rng.sample(range(A), extra):
                counts[i] += 1
        else:
            counts = [h] * A
        tab, k = [], 0
        for a in range(A):
            tab.append(perm[k:k + counts[a]])
            k += counts[a]
        tabs.append(tab)
    return tabs


def encode(B, head, letters, start, tabs):
    """letters: dict c -> (letter, u). Returns glyph list (head + payload)."""
    pos = inv(B)
    msg = list(head)
    c = start
    while c in letters:
        a, u = letters[c]
        ranks = tabs[c - start][a]
        y = ranks[int(u * len(ranks))]
        prev = B[0] if c == 1 else msg[c - 1]
        msg.append(enc_glyph(B, pos, prev, y))
        c += 1
    return msg


def plant_letters(rng, lang, eye_msgs, start):
    """Nine letter panels (dict c -> (letter, u)) sharing text exactly as the eyes' openings and copy runs."""
    bk = book(lang)
    lens = [len(m) for m in eye_msgs]
    F = [[first_diff(eye_msgs[i], eye_msgs[j]) if i != j else None for j in range(9)] for i in range(9)]
    panels = []
    for j in range(9):
        L = lens[j]
        if j == 0:
            par, fp = None, None
        else:
            par = max(range(j), key=lambda i: (F[i][j], -i))
            fp = F[par][j]
        tries = 0
        while True:
            tries += 1
            s0 = rng.randrange(0, len(bk) - L)
            own = {c: (bk[s0 + c], rng.random()) for c in range(start, L)}
            if par is None:
                break
            for c in range(start, fp):
                own[c] = panels[par][c]
            others = {panels[i][fp][0] for i in range(j) if F[i][j] == fp}
            if own[fp][0] not in others:
                break
            assert tries < 1000
        panels.append(own)
    for cp, src, ranges in COPY_RUNS:
        for a, b in ranges:
            for c in range(a, b + 1):
                panels[cp][c] = panels[src][c]
    return panels


def plant_packet(rng, lang, h, B, eye_msgs, start):
    A = len(ALPHA[lang])
    panels = plant_letters(rng, lang, eye_msgs, start)
    T = max(len(m) for m in eye_msgs)
    tabs = per_clock_tables(rng, A, h, T)
    out = []
    for j, m in enumerate(eye_msgs):
        head = [m[0]] if start == 1 else m[:3]
        out.append(encode(B, head, panels[j], start, tabs))
    return out


# ------------------------------------------------------------------ fork test
def x_q(ga, gb, Q, cens=40):
    n = min(len(ga), len(gb))
    f = next((i for i in range(n) if ga[i] != gb[i]), None)
    if f is None:
        return None
    for r in range(f + 1, n - Q + 1):
        if r - f > cens:
            break
        if all(ga[r + i] == gb[r + i] for i in range(Q)):
            return r - f
    return cens + 1  # censored


def fork_trial(rng, lang, k, B, start, burn=20, cont=60):
    bk = book(lang)
    A = len(ALPHA[lang])
    L = burn + k + cont
    s0 = rng.randrange(0, len(bk) - L)
    la = bk[s0:s0 + L]
    lb = list(la)
    for i in range(burn, burn + k):
        lb[i] = rng.choice([x for x in range(A) if x != la[i]])
    tabs = per_clock_tables(rng, A, 1, L)
    head = [50] if start == 1 else [50, 66, 5]
    da = {start + i: (la[i], 0.0) for i in range(L)}
    db = {start + i: (lb[i], 0.0) for i in range(L)}
    ga = encode(B, head, da, start, tabs)[len(head):]
    gb = encode(B, head, db, start, tabs)[len(head):]
    return {Q: x_q(ga, gb, Q) for Q in (3, 4, 13)}
