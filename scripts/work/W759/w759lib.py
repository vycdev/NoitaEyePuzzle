"""W759: generated rows keyed by the vowel/consonant/space pattern of the last 12 letters; exact naming search.

Encryption of keyed index j at payload clock t of a panel:
  r = h (code arm) or first-use number of h within the panel (first arm); h = base-4 code of the last 12 classes
  (padding 0, space 1, vowel 2, consonant 3), oldest first, h = 0 at t = 0;
  z = Q[r][C(j)] (qor 'row') or Q[r]^-1[C(j)] (qor 'inv'); Q[r] = shuffle number r of the stream copy from the stop;
  y = P[t][z] (mask W), P[t]^-1[z] (I) or z (U); P[t] = shuffle number t of the same stream copy;
  glyph = entry y of B with the preceding glyph removed (SD).
Decoding: col = Qd[r][Md[t][y]]; j = Cinv[col] (illegal if -1); the class of j extends h.
The naming search replaces the keyed order by an arbitrary naming of the A columns and branches on column classes.
"""
import os
import random
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
os.environ.setdefault("W720_IN", str(HERE / "in"))
for p in (HERE.parent / "W735", HERE.parent / "W720"):
    if p.exists():
        sys.path.insert(0, str(p))
import w735lib as W  # noqa: E402
L = W.L

P, G, HALF = L.P, L.G, L.HALF
NL = 82
DEPTH = 12
STOPS = {"s9": L.STOP9, "s82": L.STOP82, "single": L.SINGLE}
DECKSTOPS = (("D9", "s9"), ("D", "s82"), ("D", "single"))
FRAMES = (1, 3)
DRAWS = ("R", "F")
MASKS = ("W", "I", "U")
QORS = ("row", "inv")
NUMS = ("code", "first")
CRULES = ("id", "spread")
VARIANTS = ("EN27", "FI30", "A37e", "A37f", "free27", "free30", "free37")
# totals indexed by class-1: (space, vowel, consonant)
TOTALS = {"EN27": (27, (1, 5, 21)), "FI30": (30, (1, 9, 20)), "A37e": (37, (1, 5, 31)), "A37f": (37, (1, 9, 27)),
          "free27": (27, None), "free30": (30, None), "free37": (37, None)}
VOWELS = {"EN27": "AEIOU", "FI30": "AEIOUYÅÄÖ"}
EXTRA = {"EN27": "0123456789", "FI30": "0123456"}   # A37 plant symbols (consonant class, unused by the texts)
PANELS = L.PANELS
MAXT = 140


def structural_settings():
    out = []
    for ds in DECKSTOPS:
        for fr in FRAMES:
            for dr in DRAWS:
                for mk in MASKS:
                    for qo in QORS:
                        for nu in NUMS:
                            for cr in CRULES:
                                out.append((ds[0], ds[1], fr, dr, mk, qo, nu, cr))
    return out


def label(st):
    return "{}/{}/c{}/{}/{}/{}/{}/{}".format(*st)


# ------------------------------------------------------------------ generator
def shuffle_row(stop, r, draw):
    """Shuffle number r (0-based) of the stream from stop: jump 81r draws, then 81 draws."""
    s = pow(G, 81 * r, P) * stop % P
    a = list(range(NL))
    if draw == "R":
        for i in range(NL - 1, 0, -1):
            s = G * s % P
            j = (i * s + HALF) // P
            a[i], a[j] = a[j], a[i]
    else:
        for i in range(NL - 1, 0, -1):
            s = G * s % P
            j = ((i + 1) * s) // P
            a[i], a[j] = a[j], a[i]
    return a


def shuffles_seq(stop, n, draw):
    """Sequential (no jump) reference: n successive shuffles."""
    s = stop
    out = []
    for _ in range(n):
        a = list(range(NL))
        for i in range(NL - 1, 0, -1):
            s = G * s % P
            j = (i * s + HALF) // P if draw == "R" else ((i + 1) * s) // P
            a[i], a[j] = a[j], a[i]
        out.append(a)
    return out


def inverse(a):
    inv = [0] * len(a)
    for k, v in enumerate(a):
        inv[v] = k
    return inv


class RowBank:
    """Decoding tables Qd[r]: z -> column. qor 'row': z = Q[r][col] -> col = Q^-1[r][z]; 'inv': col = Q[r][z]."""

    def __init__(self, stop, draw, qor, limit=400000):
        self.stop, self.draw, self.qor, self.limit = stop, draw, qor, limit
        self.cache = {}

    def get(self, r):
        row = self.cache.get(r)
        if row is None:
            q = shuffle_row(self.stop, r, self.draw)
            row = bytes(inverse(q) if self.qor == "row" else q)
            if len(self.cache) >= self.limit:
                self.cache.clear()
            self.cache[r] = row
        return row

    def forward(self, r):
        """Encryption table: column -> z."""
        q = shuffle_row(self.stop, r, self.draw)
        return q if self.qor == "row" else inverse(q)


_MASKS = {}


def masks(stop, draw):
    """(Pf, Pi): lists of forward shuffles P[t] and their inverses, t < MAXT."""
    key = (stop, draw)
    if key not in _MASKS:
        Pf = shuffles_seq(stop, MAXT, draw)
        _MASKS[key] = (Pf, [inverse(a) for a in Pf])
    return _MASKS[key]


def unmask_table(stop, draw, mk):
    """Md[t][y] = z."""
    Pf, Pi = masks(stop, draw)
    if mk == "W":
        return Pi          # y = P[t][z]  -> z = P^-1[t][y]
    if mk == "I":
        return Pf          # y = P^-1[t][z] -> z = P[t][y]
    return [list(range(NL))] * MAXT


def mask_forward(stop, draw, mk):
    Pf, Pi = masks(stop, draw)
    if mk == "W":
        return Pf
    if mk == "I":
        return Pi
    return [list(range(NL))] * MAXT


def colmap(crule, A):
    return [j if crule == "id" else (82 * j) // A for j in range(A)]


def cinv(crule, A):
    out = [-1] * NL
    for j, c in enumerate(colmap(crule, A)):
        out[c] = j
    return out


# ------------------------------------------------------------------ eye data
_WIRES = []


def wires():
    if not _WIRES:
        _WIRES.append(L.load_wires())
    return _WIRES[0]


def sd_ranks(B, wl, frame):
    fp = B[0] if frame == 1 else 5
    return [W.sd_trace(B, w[frame:], fp) for w in wl]


def zs(B, wl, frame, stop, draw, mk):
    Y = sd_ranks(B, wl, frame)
    Md = unmask_table(stop, draw, mk)
    return [[Md[t][y] for t, y in enumerate(yp)] for yp in Y]


# ------------------------------------------------------------------ naming search
class Result:
    __slots__ = ("status", "splits", "nodes", "survivors", "nsurv", "deepest", "events", "cpu", "dead_at")

    def __init__(self):
        self.status, self.splits, self.nodes, self.nsurv, self.deepest = "EMPTY", 0, 0, 0, 0
        self.survivors, self.events, self.cpu, self.dead_at = [], None, 0.0, {}


def search(Z, getrow, Cinv, A, totals, num, depth=DEPTH, cap_splits=2_000_000, cap_cpu=1500.0, record=False,
           keep=200, preset=None):
    """Exact DFS over class assignments of the A columns. Z: list of per-panel lists of z (unmasked values).
    getrow(r) -> table z -> column. Cinv: column -> j or -1. totals: (S,V,C) or None (free).
    Returns Result; survivors are tuples cls[j] in {-1 unassigned, 1, 2, 3}."""
    res = Result()
    t0 = time.process_time()
    hmask = (1 << (2 * depth)) - 1
    first = num == "first"
    cls = [-1] * A
    rem = list(totals) if totals is not None else None
    if preset:
        for j, c in preset.items():
            cls[j] = c
            if rem is not None:
                rem[c - 1] -= 1
                assert rem[c - 1] >= 0
    npan = len(Z)
    lens = [len(z) for z in Z]
    ev = [] if record else None
    res.events = ev

    class Capped(Exception):
        pass

    def compare(js, t, u):
        """Window of clock t vs window of clock u (both >= depth): 1 equal, 0 different, else an unknown column."""
        unk = -1
        for i in range(depth):
            a = js[t - depth + i]
            b = js[u - depth + i]
            if a == b:
                continue
            ca, cb = cls[a], cls[b]
            if ca < 0 or cb < 0:
                if unk < 0:
                    unk = a if ca < 0 else b
                continue
            if ca != cb:
                return 0
        return 1 if unk < 0 else 2 + unk

    def advance_first(states):
        """Lazy first-use arm: r_t = t for t < depth; later the first-use number of the class window, decided by
        comparing with earlier representative windows; block only when a comparison is undetermined."""
        new = []
        for p in range(npan):
            t, js, reps, bj = states[p]
            n = lens[p]
            if t >= n or (bj >= 0 and cls[bj] < 0):
                new.append(states[p])
                continue
            js, reps = list(js), list(reps)
            Zp = Z[p]
            bj = -1
            while t < n:
                if t < depth:
                    r = t
                    newrep = False
                else:
                    r = -1
                    blocked = -1
                    for k, u in enumerate(reps):
                        c = compare(js, t, u)
                        if c == 1:
                            r = depth + k
                            break
                        if c >= 2 and blocked < 0:
                            blocked = c - 2
                    if r < 0:
                        if blocked >= 0:
                            bj = blocked
                            break
                        r = depth + len(reps)
                        newrep = True
                    else:
                        newrep = False
                j = Cinv[getrow(r)[Zp[t]]]
                if j < 0:
                    return None, (p, t)
                if newrep:
                    reps.append(t)
                js.append(j)
                t += 1
            new.append((t, js, reps, bj))
        return new, None

    def advance(states):
        if first:
            return advance_first(states)
        new = []
        for p in range(npan):
            t, h, d, bj = states[p]
            n = lens[p]
            if t >= n or (bj >= 0 and cls[bj] < 0):
                new.append(states[p])
                continue
            Zp = Z[p]
            bj = -1
            while t < n:
                j = Cinv[getrow(h)[Zp[t]]]
                if j < 0:
                    return None, (p, t)
                c = cls[j]
                if c < 0:
                    bj = j
                    break
                h = ((h << 2) | c) & hmask
                t += 1
            new.append((t, h, d, bj))
        return new, None

    def rec(states):
        res.nodes += 1
        new, dead = advance(states)
        if dead is not None:
            if record:
                ev.append(("D", dead[0], dead[1]))
            res.dead_at[dead] = res.dead_at.get(dead, 0) + 1
            return
        tot = sum(s[0] for s in new)
        if tot > res.deepest:
            res.deepest = tot
        # choose the blocked column of the least advanced unfinished panel
        best = None
        for p in range(npan):
            t, h, d, bj = new[p]
            if t < lens[p]:
                if best is None or t < best[0]:
                    best = (t, bj)
        if best is None:
            res.nsurv += 1
            if len(res.survivors) < keep:
                res.survivors.append(tuple(cls))
            if record:
                ev.append(("L",))
            return
        j = best[1]
        res.splits += 1
        if res.splits > cap_splits or (res.splits & 1023) == 0 and time.process_time() - t0 > cap_cpu:
            raise Capped()
        opts = [c for c in (1, 2, 3) if rem is None or rem[c - 1] > 0]
        if record:
            ev.append(("S", j, tuple(opts)))
        for c in opts:
            cls[j] = c
            if rem is not None:
                rem[c - 1] -= 1
            rec(new)
            if rem is not None:
                rem[c - 1] += 1
        cls[j] = -1

    init = [((0, [], [], -1) if first else (0, 0, None, -1)) for _ in range(npan)]
    try:
        rec(init)
        res.status = "SURVIVORS" if res.nsurv else "EMPTY"
    except Capped:
        res.status = "CAPPED"
    res.cpu = time.process_time() - t0
    return res


def decode_full(Z, getrow, Cinv, cls, num, depth=DEPTH):
    """Fully named decode (no branching). Returns per panel the list of decoded j until the first illegal symbol."""
    hmask = (1 << (2 * depth)) - 1
    out = []
    for Zp in Z:
        h, d, js = 0, {}, []
        for t in range(len(Zp)):
            if num == "first":
                r = d.get(h)
                if r is None:
                    r = len(d)
                    d[h] = r
            else:
                r = h
            j = Cinv[getrow(r)[Zp[t]]]
            if j < 0:
                break
            js.append(j)
            h = ((h << 2) | cls[j]) & hmask
        out.append(js)
    return out


# ------------------------------------------------------------------ forward encoder (plants)
def encode_panel(js, cls, B, frame, prefix, stop, draw, mk, qor, num, crule, A, bank_fwd, depth=DEPTH):
    """js: keyed indices of the payload letters. Returns the full wire (prefix + payload glyphs)."""
    hmask = (1 << (2 * depth)) - 1
    C = colmap(crule, A)
    Mf = mask_forward(stop, draw, mk)
    fp = B[0] if frame == 1 else 5
    h, d, ys = 0, {}, []
    for t, j in enumerate(js):
        if num == "first":
            r = d.get(h)
            if r is None:
                r = len(d)
                d[h] = r
        else:
            r = h
        z = bank_fwd(r)[C[j]]
        ys.append(Mf[t][z])
        h = ((h << 2) | cls[j]) & hmask
    return list(prefix) + W.sd_encode(B, ys, fp)


class FwdBank:
    def __init__(self, stop, draw, qor):
        self.b = RowBank(stop, draw, qor)
        self.cache = {}

    def __call__(self, r):
        v = self.cache.get(r)
        if v is None:
            v = self.b.forward(r)
            self.cache[r] = v
        return v


# ------------------------------------------------------------------ texts
def alphabet(lang, size):
    a = L.ALPHA[lang]
    return a if size == len(a) else a + EXTRA[lang]


def letter_class(ch, lang):
    if ch == " ":
        return 1
    return 2 if ch in VOWELS[lang] else 3


def make_plant_text(rng, lang, lengths, start):
    """Nine excerpts with the eye payload lengths, W744 copies and class-preserving edits at the fork sites."""
    book = L.book(lang)
    pans = []
    for n in lengths:
        o = rng.randrange(len(book) - n + 1)
        pans.append(list(book[o:o + n]))
    E1, W1, E2, E4, W4, E5 = 0, 1, 2, 6, 7, 8
    for src, dst, last in ((E1, W1, 49), (E4, E5, 31), (E1, E2, 24), (E4, W4, 20)):
        m = last - start + 1
        pans[dst][:m] = pans[src][:m]
    vow = VOWELS[lang]
    cons = [c for c in L.ALPHA[lang] if c != " " and c not in vow]
    edited = []
    for p, cs in ((W1, [25, 26, 27, 28, 33, 34, 35, 36]), (E5, [21, 22, 23, 24, 28])):
        for c in cs:
            t = c - start
            ch = pans[p][t]
            if ch == " ":
                continue
            pool = [x for x in (vow if ch in vow else cons) if x != ch]
            pans[p][t] = rng.choice(pool)
            edited.append((p, t))
    return ["".join(x) for x in pans], edited
