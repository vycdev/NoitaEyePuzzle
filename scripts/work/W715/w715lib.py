"""W715 primary implementation: word-reset keyed Park-Miller feedback machine, literal decoder,
segment-join search (I1) over arbitrary word keys k[0..W].

Machine (one event per plaintext symbol x, list L = B without previous glyph g, stable order):
  u = 16807 s mod p ; d = R(NL) from u ; emit L[(x + k[j] + d) mod NL]
  space  -> s = stop, j = 0
  letter -> s = (u + z) mod p  or  u*z mod p, z = 1 + glyph or 1 + B^-1[glyph]; j += 1; zero state = fault
"""
import json, csv, sys
from pathlib import Path

_HERE = Path(__file__).resolve()
if (_HERE.parents[1] / "mirror").exists():
    ROOT = _HERE.parents[1] / "mirror"; OUT = _HERE.parents[1] / "out"
else:  # repository layout scripts/work/W715/
    ROOT = _HERE.parents[3]; OUT = ROOT / "results/work/W715"

P = 2147483647
G = 16807
S = 234899046
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
STOPS = {"D": 278659395, "D9": 1465118639}
ALPHA = {"EN27": 27, "FI30": 30, "A37": 37}   # alphabet size incl. space; space = last index
RENDER = {"EN27": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ", "FI30": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "}
WCAP = 32


def load():
    msg = json.loads((ROOT / "data/derived/messages.json").read_bytes())["messages"]
    wires = [list(msg[n]["values"]) for n in NAMES]
    rows = [[] for _ in NAMES]
    with (ROOT / "data/derived/trigrams.csv").open() as f:
        for r in csv.DictReader(f):
            b = rows[NAMES.index(r["message"])]
            assert int(r["index"]) == len(b)
            v = int(r["value"]); assert v == int(r["digits_base5"], 5)
            b.append(v)
    assert wires == rows and [w[0] for w in wires] == C0
    assert sum(len(w) - 1 for w in wires) == 1027
    for w in wires:
        assert w[1:3] == [66, 5]
        assert all(w[i] != w[i + 1] for i in range(len(w) - 1))
    return wires


def R(n, s):
    return ((n - 1) * s + P // 2) // P


def build(stop_swaps):
    d = list(range(83)); s = S
    for i in range(82, 82 - stop_swaps, -1):
        s = G * s % P
        j = R(i + 1, s)
        d[i], d[j] = d[j], d[i]
    return d, s


def decks():
    D, sD = build(82)
    D9, s9 = build(9)
    assert sD == STOPS["D"] and s9 == STOPS["D9"]
    for B in (D, D9):
        assert B[74:] == C0
    return {"D": D, "D9": D9}


class Cell:
    """One machine setting. B: full deck (NL+1 cards), stop: reset state."""

    def __init__(self, B, stop, frame, upd, zmode, name=""):
        self.B = list(B); self.stop = stop; self.frame = frame; self.upd = upd; self.zmode = zmode
        self.NL = len(B) - 1
        self.name = name
        self.slot = {c: i for i, c in enumerate(B)}
        self.lists = {g: [c for c in B if c != g] for g in B}
        self.idx = {g: {c: i for i, c in enumerate(L)} for g, L in self.lists.items()}

    def z(self, c):
        return 1 + c if self.zmode == "gl" else 1 + self.slot[c]

    def nxt(self, u, c):
        zz = self.z(c)
        return (u + zz) % P if self.upd == "add" else (u * zz) % P

    def frame_split(self, wire):
        """returns (prefix kept verbatim, body sequence, initial previous glyph)"""
        if self.frame == "c1":
            return wire[:1], wire[1:], self.B[0]
        assert self.frame == "c3"
        return wire[:3], wire[3:], wire[2]


def cells(dk):
    out = []
    for dn in ("D", "D9"):
        for fr in ("c1", "c3"):
            for up in ("add", "mul"):
                for zm in ("gl", "sl"):
                    out.append(Cell(dk[dn], STOPS[dn], fr, up, zm, f"{dn}/{fr}/{up}/{zm}"))
    return out


# ---------------- encoder / literal decoder ----------------

def encode(cell, xs, prev, key, A):
    """xs: plaintext symbols (space = A-1). key: function j -> k[j]."""
    sp = A - 1; NL = cell.NL
    s = cell.stop; j = 0; out = []
    for x in xs:
        u = G * s % P
        d = R(NL, u)
        c = cell.lists[prev][(x + key(j) + d) % NL]
        out.append(c)
        if x == sp:
            s = cell.stop; j = 0
        else:
            s = cell.nxt(u, c); j += 1
            if s == 0:
                raise ZeroDivisionError("zero state")
        prev = c
    return out


def decode_literal(cell, seq, prev, key, A):
    """deterministic decode; returns xs (with -1 for illegal), flags list ('ok','ill','empty','zero')."""
    sp = A - 1; NL = cell.NL
    s = cell.stop; j = 0; xs = []; fl = []
    for c in seq:
        u = G * s % P
        d = R(NL, u)
        x = (cell.idx[prev][c] - d - key(j)) % NL
        if x == sp:
            xs.append(x); fl.append("empty" if j == 0 else "ok")
            s = cell.stop; j = 0
        else:
            xs.append(x if x < sp else -1); fl.append("ok" if x < sp else "ill")
            s = cell.nxt(u, c); j += 1
            if s == 0:
                fl[-1] = "zero"; s = cell.stop  # cannot happen in practice; keep decoding
        prev = c
    return xs, fl


# ---------------- traces and segment join (I1) ----------------

def traces(cell, seq, prev0, W=WCAP):
    """For every possible word start q: list of (a_q(j), letter_ok) for j = 0..W while in range.
    a = (index of glyph in L(previous glyph) - d) mod NL; letter_ok False if a letter here gives zero state."""
    NL = cell.NL
    T = []
    for q in range(len(seq)):
        s = cell.stop; prev = seq[q - 1] if q > 0 else prev0
        tr = []
        for j in range(W + 1):
            if q + j >= len(seq):
                break
            c = seq[q + j]
            u = G * s % P
            d = R(NL, u)
            a = (cell.idx[prev][c] - d) % NL
            ns = cell.nxt(u, c)
            tr.append((a, ns != 0))
            s = ns if ns != 0 else 1  # after a zero fault no letter path continues (letter_ok False)
            prev = c
        T.append(tr)
    return T


def masks(NL, A):
    sp = A - 1
    full = (1 << NL) - 1
    LET = []
    SPK = []
    for a in range(NL):
        m = 0
        for x in range(sp):
            m |= 1 << ((a - x) % NL)
        LET.append(m)
        SPK.append(1 << ((a - sp) % NL))
    return full, LET, SPK


class Cap(Exception):
    pass


def segment_join(panels, NL, A, W=WCAP, cap=2_000_000, want_solutions=True, forced=None, forbid=None,
                 sol_limit=None):
    """panels: list of trace tables (from traces()). Returns dict with solutions list of
    (tuple of per-panel space-position tuples, domains tuple), count, branches, capped.
    forced[pi] / forbid[pi]: sets of body positions that must / must not be spaces."""
    full, LET, SPK = masks(NL, A)
    n = len(panels)
    lens = [len(t) for t in panels]
    forced = forced or [set() for _ in range(n)]
    forbid = forbid or [set() for _ in range(n)]
    sols = []
    stats = {"branches": 0, "memo_hits": 0}
    fail = set()

    def options(pi, q, doms):
        """all (next position, new doms, space position or None) for a word starting at q"""
        tr = panels[pi][q]; L = lens[pi]
        out = []
        nd = list(doms)
        for m in range(0, W + 1):
            # position q+m is either the terminal space (if m >= 1) or letter m
            if q + m >= L:
                # unterminated final word of m letters (m >= 1)
                if m >= 1:
                    out.append((L, tuple(nd), None))
                break
            a, lok = tr[m]
            pos = q + m
            if m >= 1 and pos not in forbid[pi]:
                t = nd[m] & SPK[a]
                if t:
                    nd2 = nd[:]; nd2[m] = t
                    out.append((pos + 1, tuple(nd2), pos))
            if m == W or not lok or pos in forced[pi]:
                break
            t = nd[m] & LET[a]
            if not t:
                break
            nd[m] = t
        return out

    def rec(pos, doms, spaces):
        # choose the panel with the smallest current position (round robin); ties by index
        best = None
        for pi in range(n):
            if pos[pi] < lens[pi] and (best is None or pos[pi] < pos[best]):
                best = pi
        if best is None:
            if sol_limit is None or len(sols) < sol_limit:
                sols.append((tuple(tuple(s) for s in spaces), doms))
            stats["count"] = stats.get("count", 0) + 1
            return True
        key = (pos, doms)
        if key in fail:
            stats["memo_hits"] += 1
            return False
        found = False
        for npos, nd, spc in options(best, pos[best], doms):
            stats["branches"] += 1
            if stats["branches"] > cap:
                raise Cap()
            p2 = list(pos); p2[best] = npos
            if spc is not None:
                spaces[best].append(spc)
            if rec(tuple(p2), nd, spaces):
                found = True
            if spc is not None:
                spaces[best].pop()
        if not found:
            fail.add(key)
        return found

    capped = False
    try:
        rec(tuple(0 for _ in range(n)), tuple(full for _ in range(W + 1)), [[] for _ in range(n)])
    except Cap:
        capped = True
    return {"solutions": sols, "count": stats.get("count", 0), "branches": stats["branches"],
            "memo_hits": stats["memo_hits"], "capped": capped}


def states_along(cell, seq, prev0, spaces):
    """key-free (s, j) before every event given the set of space positions."""
    sp = set(spaces)
    s = cell.stop; j = 0; out = []
    prev = prev0
    for t, c in enumerate(seq):
        out.append((s, j))
        u = G * s % P
        if t in sp:
            s = cell.stop; j = 0
        else:
            s = cell.nxt(u, c); j += 1
        prev = c
    return out


# ---------------- plaintext helpers ----------------

def norm_text(path, A):
    import unicodedata
    raw = unicodedata.normalize("NFC", Path(path).read_text(encoding="utf-8")).upper()
    letters = RENDER["EN27" if A == 27 else "FI30"][:-1]
    out = []; last_sp = True
    for ch in raw:
        if ch in letters:
            out.append(letters.index(ch)); last_sp = False
        elif not last_sp:
            out.append(A - 1); last_sp = True
    return out


def render(xs, A):
    alph = RENDER["EN27" if A == 27 else "FI30"]
    return "".join("#" if x < 0 else alph[x] for x in xs)
