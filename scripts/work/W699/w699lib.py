"""W699 core: Park-Miller plaintext/ciphertext feedback decoder (primary implementation)."""
import json, csv
from pathlib import Path

_HERE = Path(__file__).resolve()
if (_HERE.parents[1] / "mirror").exists():          # private work folder
    ROOT = _HERE.parents[1] / "mirror"; OUT = _HERE.parents[1]; GEN = OUT / "generated"
else:                                                # repository: scripts/work/W699/
    ROOT = _HERE.parents[3]; OUT = ROOT / "results/work/W699"; GEN = ROOT / "generated/work_W699"
P = 2147483647
G = 16807
S = 234899046
H = 278659395
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]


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
    return wires


def R(n, s):
    """batch notation R(n) = floor(((n-1)s + floor(p/2))/p)"""
    return ((n - 1) * s + P // 2) // P


def shuffle_states(stop):
    """identity deck after `stop` descending swaps (i=82..83-stop) with R(i+1); return deck, state"""
    d = list(range(83)); s = S
    for i in range(82, 82 - stop, -1):
        s = G * s % P
        j = R(i + 1, s)
        d[i], d[j] = d[j], d[i]
    return d, s


def lists_for(B, mode):
    """For each previous glyph g: the 82-card list used when g was the previous emission."""
    pos = {c: i for i, c in enumerate(B)}
    out = {}
    for g in range(83):
        if mode == "lin":
            out[g] = [c for c in B if c != g]
        else:  # cyclic: start just after g in B, omit g
            k = pos[g]
            out[g] = [B[(k + 1 + t) % 83] for t in range(82)]
    return out


def dval(u, dmode):
    return R(82, u) if dmode == "R" else u % 82


def nxt(u, z, fb):
    if fb == "add":
        return (u + z) % P
    if fb == "addG":
        return (u + G * z) % P
    if fb == "mul":
        return (u * z) % P
    if fb == "none":
        return u
    raise ValueError(fb)


class ZeroState(Exception):
    pass


def decode(seq, prev, B, s0, lmode, dmode, sign, zmode, fb, lists=None):
    """seq: observed glyphs; prev: preceding frame glyph. Returns xs, states (state before each event), final."""
    L = lists or lists_for(B, lmode)
    idx = {g: {c: i for i, c in enumerate(L[g])} for g in L}
    s = s0; xs = []; st = []
    for c in seq:
        st.append(s)
        u = G * s % P
        d = dval(u, dmode)
        if c == prev:
            raise ValueError("double")
        index = idx[prev][c]
        x = (index - sign * d) % 82
        xs.append(x)
        z = x + 1 if zmode == "x" else c + 1
        s = nxt(u, z, fb)
        if s == 0:
            raise ZeroState(len(xs))
        prev = c
    return xs, st, s


def encode(xs, prev, B, s0, lmode, dmode, sign, zmode, fb, lists=None):
    L = lists or lists_for(B, lmode)
    s = s0; out = []
    for x in xs:
        u = G * s % P
        d = dval(u, dmode)
        c = L[prev][(x + sign * d) % 82]
        out.append(c)
        z = x + 1 if zmode == "x" else c + 1
        s = nxt(u, z, fb)
        if s == 0:
            raise ZeroState(len(out))
        prev = c
    return out, s
