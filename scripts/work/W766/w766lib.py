"""W766 library: does one fixed card relabelling sigma explain the eyes' forks?

Standard library only. Paths are passed in; nothing here reads files on import.
"""
import csv
import json
import unicodedata

NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
IDX = {s: i for i, s in enumerate(SHORT)}
P31 = 2 ** 31 - 1
S0 = 234899046
DEALT = [50, 80, 36, 76, 63, 34, 27, 77, 33]


# ------------------------------------------------------------------ data
def load_messages(path):
    d = json.load(open(path))["messages"]
    return [list(d[n]["values"]) for n in NAMES]


def load_trigrams(path):
    out = {n: {} for n in NAMES}
    with open(path, newline="") as f:
        for row in csv.DictReader(f):
            dg = row["digits_base5"]
            out[row["message"]][int(row["index"])] = int(dg[0]) * 25 + int(dg[1]) * 5 + int(dg[2])
    return [[out[n][i] for i in range(len(out[n]))] for n in NAMES]


def replay_deck():
    deck = list(range(83))
    s = S0
    for i in range(82, 0, -1):
        s = 16807 * s % P31
        j = (i * s + P31 // 2) // P31
        deck[i], deck[j] = deck[j], deck[i]
    assert deck[74:] == DEALT and s == 278659395
    return deck


# ------------------------------------------------------------------ sigma check (route 1: partial bijection)
def starts(gP, gQ):
    n = min(len(gP), len(gQ))
    return [c for c in range(2, n) if gP[c] == gQ[c] and gP[c - 1] != gQ[c - 1]]


def sigma_extent(gP, gQ, a, end=None):
    """Extend from cell a while pairs gP[b] -> gQ[b] fit one partial bijection.
    Returns dict(L, conflict (cell or None), kind, sub, fmap)."""
    n = min(len(gP), len(gQ)) if end is None else end
    f, g = {}, {}
    for b in range(a, n):
        x, y = gP[b], gQ[b]
        kind = None
        if x in f and f[x] != y:
            kind, prev = "IMG", (x, f[x])
        elif y in g and g[y] != x:
            kind, prev = "PRE", (g[y], y)
        if kind:
            prev_fixed = prev[0] == prev[1]
            if x == y:
                sub = "moved->fixed"
            elif prev_fixed:
                sub = "fixed->moved"
            else:
                sub = "moved->moved"
            return dict(L=b - a, conflict=b, kind=kind, sub=sub, pair=(x, y), prev=prev, fmap=dict(f))
        f[x] = y
        g[y] = x
    return dict(L=n - a, conflict=None, kind="boundary", sub=None, pair=None, prev=None, fmap=dict(f))


def fits(fmap, x, y):
    """Does pair x->y fit the partial bijection fmap? Returns 'implied', 'fits' or 'conflict'."""
    inv = {v: k for k, v in fmap.items()}
    if x in fmap:
        return "implied" if fmap[x] == y else "conflict"
    if y in inv:
        return "conflict"
    return "fits"


# ------------------------------------------------------------------ sigma check (route 2: isomorphic windows)
def iso_extent(gP, gQ, a, end=None):
    """Independent route: longest L such that gP[a:a+L] and gQ[a:a+L] have identical equality kernels."""
    n = min(len(gP), len(gQ)) if end is None else end
    L = 0
    for b in range(a, n):
        ok = True
        for i in range(a, b):
            if (gP[i] == gP[b]) != (gQ[i] == gQ[b]):
                ok = False
                break
        if not ok:
            return L, b
        L += 1
    return L, None


# ------------------------------------------------------------------ fork length
def fork_length(gP, gQ, first, Q, cap=40):
    """X_Q: offset (from first difference) of the start of the first run of Q equal glyphs; censored at cap.
    Returns (X, censored)."""
    n = min(len(gP), len(gQ))
    run = 0
    for off in range(0, cap + Q):
        c = first + off
        if c >= n:
            break
        if gP[c] == gQ[c]:
            run += 1
            if run == Q:
                X = off - Q + 1
                if X > cap:
                    return cap, True
                return X, False
        else:
            run = 0
    return cap, True


def longest_equal_run(gP, gQ, a):
    n = min(len(gP), len(gQ))
    best = run = 0
    for c in range(a, n):
        if gP[c] == gQ[c]:
            run += 1
            best = max(best, run)
        else:
            run = 0
    return best


# ------------------------------------------------------------------ text
def normalise(path, finnish):
    raw = open(path, encoding="utf-8", errors="replace").read()
    s = unicodedata.normalize("NFC", raw).upper()
    alpha = "ABCDEFGHIJKLMNOPQRSTUVWXYZ" + ("ÅÄÖ" if finnish else "")
    out = []
    sp = False
    for ch in s:
        if ch in alpha:
            out.append(ch)
            sp = False
        elif not sp:
            out.append(" ")
            sp = True
    t = "".join(out).strip()
    A = alpha + " "
    idx = {ch: i for i, ch in enumerate(A)}
    return [idx[ch] for ch in t], A
