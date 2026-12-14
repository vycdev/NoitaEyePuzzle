"""W774 library: eye windows, tap-set menu, echo cancellation counts (Python reference), nulls and plants.
Inputs are exact repository paths under ROOT (default: repository root)."""
import csv
import json
import os
import random
import struct
import subprocess
import unicodedata

ROOT = os.environ.get("W774_ROOT", ".")
OUT = os.environ.get("W774_OUT", os.path.join(ROOT, "generated", "work_W774"))
HERE = os.path.dirname(os.path.abspath(__file__))
ECHO_EXE = os.environ.get("W774_ECHO", os.path.join(OUT, "echo.exe" if os.name == "nt" else "echo"))

NAMES = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
SHORT = ["E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5"]
IDX = {s: i for i, s in enumerate(SHORT)}
PAIRS = [("E1", "W1"), ("E4", "E5"), ("E1", "E2"), ("W1", "E2"), ("E4", "W4"), ("W4", "E5")]
PART_RUN = 10  # a pair has parted at the first run of >= 10 consecutive unequal cells
EN = "ABCDEFGHIJKLMNOPQRSTUVWXYZ "
FI = "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ "
KAL = {"EN": ("data/reference_texts/kalevala_english_pg5186.txt", EN),
       "FI": ("data/reference_texts/kalevala_finnish_pg7000.txt", FI)}


# ------------------------------------------------------------------ data
def load_messages():
    d = json.load(open(os.path.join(ROOT, "data/derived/messages.json")))["messages"]
    msgs = [list(d[n]["values"]) for n in NAMES]
    tri = {n: {} for n in NAMES}
    with open(os.path.join(ROOT, "data/derived/trigrams.csv"), newline="") as f:
        for row in csv.DictReader(f):
            dg = row["digits_base5"]
            tri[row["message"]][int(row["index"])] = int(dg[0]) * 25 + int(dg[1]) * 5 + int(dg[2])
    for n, m in zip(NAMES, msgs):
        assert [tri[n][i] for i in range(len(tri[n]))] == m, n
    return msgs


def menu():
    S = [(j,) for j in range(1, 41)]
    S += [(a, b) for a in range(1, 41) for b in range(a + 1, 41)]
    assert len(S) == 820
    return S


def testable(S):
    return max(S) <= 21


# ------------------------------------------------------------------ windows
def window(A, B):
    """Return (f, e, U) for aligned glyph lists A, B; U = set of unequal cells in f..e."""
    L = min(len(A), len(B))
    eq = [A[i] == B[i] for i in range(L)]
    f = next(i for i in range(1, L) if not eq[i])
    e = None
    run = 0
    last_eq = None
    for i in range(f, L):
        if eq[i]:
            last_eq = i
            run = 0
        else:
            run += 1
            if run >= PART_RUN:
                break
    e = last_eq if last_eq is not None else f
    U = frozenset(i for i in range(f, e + 1) if not eq[i])
    return f, e, U


def eye_windows(msgs):
    out = []
    for a, b in PAIRS:
        f, e, U = window(msgs[IDX[a]], msgs[IDX[b]])
        out.append({"pair": a + "/" + b, "f": f, "e": e, "U": sorted(U)})
    return out


def runs(f, e, U):
    """Alternating runs from f: list of (kind, length), kind 'u' or 'e'."""
    out = []
    for c in range(f, e + 1):
        k = "u" if c in U else "e"
        if out and out[-1][0] == k:
            out[-1][1] += 1
        else:
            out.append([k, 1])
    return [tuple(r) for r in out]


# ------------------------------------------------------------------ reference echo count (independent of echo.c)
def cmin_py(f, e, U, S):
    """Exact min cancellations. Independent route: recursion over unequal cells from the HIGHEST down, with sets."""
    U = sorted(U, reverse=True)
    if not U:
        return 0
    eqcells = set(range(1, e + 1)) - set(U)
    best = [10 ** 9]

    def foot(p):
        return {c for c in [p] + [p + j for j in S] if c <= e}

    def go(i, changed):
        cost = len(changed & eqcells)
        if cost >= best[0]:
            return
        while i < len(U) and U[i] in changed:
            i += 1
        if i == len(U):
            best[0] = cost
            return
        u = U[i]
        for p in [u] + [u - j for j in S]:
            if p >= 1:
                go(i + 1, changed | foot(p))

    go(0, set())
    return best[0]


def cmin_brute(f, e, U, S):
    """Exhaustive over all P subsets of 1..e (tiny windows only)."""
    U = set(U)
    best = 10 ** 9
    cells = list(range(1, e + 1))
    for mask in range(1 << e):
        ch = set()
        for i, c in enumerate(cells):
            if mask >> i & 1:
                ch.add(c)
                for j in S:
                    if c + j <= e:
                        ch.add(c + j)
        if U <= ch:
            best = min(best, len(ch - U))
    return best


# ------------------------------------------------------------------ C driver
def run_echo(reps, tag, perwin=False):
    """reps: list of replicates, each a list of (e, U) per window (same window count). Returns bytes array."""
    os.makedirs(OUT, exist_ok=True)
    fin = os.path.join(OUT, tag + ".in")
    fout = os.path.join(OUT, tag + ".out")
    nwin = len(reps[0])
    with open(fin, "wb") as f:
        f.write(struct.pack("<ii", len(reps), nwin))
        for r in reps:
            assert len(r) == nwin
            for e, U in r:
                m = 0
                for c in U:
                    assert 1 <= c <= e <= 62
                    m |= 1 << c
                f.write(struct.pack("<iiQ", e, 0, m))
    args = [ECHO_EXE, fin, fout] + (["w"] if perwin else [])
    subprocess.run(args, check=True)
    data = open(fout, "rb").read()
    os.remove(fin)
    return data


# ------------------------------------------------------------------ nulls
def null_uniform(rng, f, e, U):
    n = len(U)
    if n == 0:
        return frozenset()
    rest = list(range(f + 1, e + 1))
    return frozenset([f] + rng.sample(rest, n - 1))


def null_shapes(rng, f, e, U):
    rs = runs(f, e, U)
    ul = [l for k, l in rs if k == "u"]
    el = [l for k, l in rs if k == "e"]
    rng.shuffle(ul)
    rng.shuffle(el)
    out = set()
    c = f
    for i in range(len(rs)):
        if i % 2 == 0:
            l = ul[i // 2]
            out.update(range(c, c + l))
        else:
            l = el[i // 2]
        c += l
    assert c == e + 1
    return frozenset(out)


# ------------------------------------------------------------------ plants
_TEXT = {}


def text(lang):
    if lang not in _TEXT:
        path, letters = KAL[lang]
        s = unicodedata.normalize("NFC", open(os.path.join(ROOT, path), encoding="utf-8").read()).upper()
        out = []
        sp = True
        for ch in s:
            if ch in letters:
                out.append(ch)
                sp = False
            elif not sp:
                out.append(" ")
                sp = True
        _TEXT[lang] = "".join(out).strip()
    return _TEXT[lang]


def plant_pair(rng, lang, f, e, maxtap=40):
    """Two plaintexts on positions 1-maxtap .. e (dict pos->letter), shared except two word-like edits."""
    T = text(lang)
    lo = 1 - maxtap
    n = e - lo + 1
    s0 = rng.randrange(0, len(T) - n - 10)
    x = {lo + i: T[s0 + i] for i in range(n)}
    y = dict(x)
    k1 = rng.randint(1, 4)
    while True:
        s1 = rng.randrange(0, len(T) - 10)
        if T[s1] != x[f]:
            break
    for i in range(k1):
        if f + i <= e:
            y[f + i] = T[s1 + i]
    a2 = f + k1 + 1
    if a2 <= e:
        st = rng.randint(a2, e)
        k2 = rng.randint(1, 4)
        s2 = rng.randrange(0, len(T) - 10)
        for i in range(k2):
            if st + i <= e:
                y[st + i] = T[s2 + i]
    return x, y


def plant_mask(rng, x, y, f, e, S):
    """Unequal output cells in f..e under a random per-clock table with taps S (S = () is memory 0)."""
    U = set()
    for t in range(f, e + 1):
        same_x = x[t] == y[t]
        same_k = all(x[t - j] == y[t - j] for j in S)
        if same_x and same_k:
            continue
        if same_k:  # only x changed: injective
            U.add(t)
        elif rng.randrange(83) != 0:  # key changed: independent outputs, equal w.p. 1/83
            U.add(t)
    return frozenset(U)


def plant_packet(rng, wins, S, lang):
    out = []
    for w in wins:
        x, y = plant_pair(rng, lang, w["f"], w["e"])
        U = plant_mask(rng, x, y, w["f"], w["e"], S)
        # the window's first cell is forced unequal by construction (x[f] changes, key unchanged)
        out.append((w["e"], U))
    return out
