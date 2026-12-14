"""W711 primary implementation: contiguous-pool homophones on a seeded deck with one shared cursor per panel.

Laws: 'pause' (advance+draw only when the reduced pool has >=2 cards) and 'always' (advance every event).
Exact search over all partitions of the 83 deck slots into exactly A contiguous pools.
"""
import csv
import json
from math import comb
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2] if (HERE.parents[2] / "data" / "derived").exists() else None
_REPO = {"messages.json": "data/derived/messages.json", "trigrams.csv": "data/derived/trigrams.csv",
         "replay.json": "results/work/W688/replay.json", "deck.json": "results/work/W671/deck.json",
         "kal_en.txt": "data/reference_texts/kalevala_english_pg5186.txt",
         "kal_fi.txt": "data/reference_texts/kalevala_finnish_pg7000.txt"}


def src(name):
    """Local copy next to the script, else the repository path (scripts/work/W711 -> repo root)."""
    p = HERE / name
    if p.exists() or ROOT is None:
        return p
    return ROOT / _REPO[name]
P = 2147483647
G = 16807
HALF = P // 2
SEED = 234899046
ORDER = ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5"]
EYE_TAIL = [50, 80, 36, 76, 63, 34, 27, 77, 33]


def R(n, s):
    return ((n - 1) * s + HALF) // P


def shuffle(nswaps, singleton=False):
    s = SEED
    deck = list(range(83))
    for i in range(82, 82 - nswaps, -1):
        s = G * s % P
        j = R(i + 1, s)
        deck[i], deck[j] = deck[j], deck[i]
    if singleton:
        s = G * s % P
    return deck, s


def decks():
    d9, s9 = shuffle(9)
    d, s82 = shuffle(82)
    _, s83 = shuffle(82, singleton=True)
    assert d9[74:] == EYE_TAIL and d[74:] == EYE_TAIL
    assert (s9, s82, s83) == (1465118639, 278659395, 1914101305)
    rep = json.load(open(src("replay.json")))["deals"]["R"]
    assert rep["9"]["deck"] == d9 and rep["82"]["deck"] == d and rep["83"]["deck"] == d
    assert (rep["9"]["stop"], rep["82"]["stop"], rep["83"]["stop"]) == (s9, s82, s83)
    dj = json.load(open(src("deck.json")))
    assert dj["initial_state"] == SEED
    return {"D9": (d9, s9), "D82": (d, s82), "D83": (d, s83)}


def load_eyes():
    m = json.load(open(src("messages.json")))["messages"]
    rows = [m[k]["values"] for k in ORDER]
    # cross-check against trigrams.csv
    tri = {}
    with open(src("trigrams.csv"), newline="") as f:
        for r in csv.DictReader(f):
            tri.setdefault(r["message"], {})[int(r["index"])] = int(r["value"])
            d = r["digits_base5"]
            assert int(d[0]) * 25 + int(d[1]) * 5 + int(d[2]) == int(r["value"])
    for k, row in zip(ORDER, rows):
        t = tri[k]
        assert [t[i] for i in range(len(t))] == row, k
    assert [r[0] for r in rows] == EYE_TAIL
    return rows


def events(rows, B, frame):
    """Per panel list of (x, y): slot of emitted card, slot of excluded previous glyph (-1 none)."""
    pos = [0] * 83
    for i, c in enumerate(B):
        pos[c] = i
    out = []
    for row in rows:
        ev = []
        if frame == "c1":
            prev = None
            start = 1
        elif frame == "c3":
            assert row[1] == 66 and row[2] == 5
            prev = 5
            start = 3
        else:
            raise ValueError(frame)
        for c in row[start:]:
            ev.append((pos[c], -1 if prev is None else pos[prev]))
            prev = c
        out.append(ev)
    return out


def states(s0, n):
    st = [s0]
    s = s0
    for _ in range(n):
        s = G * s % P
        st.append(s)
    return st  # st[d] = state after d advances


def check_interval(a, b, evs, st):
    """always-law admissibility of [a,b] given list of (k, x, y) with a<=x<=b; k = 0-based event count."""
    for k, x, y in evs:
        n = b - a + 1 - (1 if a <= y <= b else 0)
        idx = x - a - (1 if a <= y < x else 0)
        if idx != R(n, st[k + 1]):
            return False
    return True


def always_dp(evp, st, nslots=83):
    """Return (adm matrix, counts[k] = #partitions into k admissible intervals)."""
    byslot = [[] for _ in range(nslots)]
    for ev in evp:
        for k, (x, y) in enumerate(ev):
            byslot[x].append((k, x, y))
    adm = [[False] * nslots for _ in range(nslots)]
    for a in range(nslots):
        inside = []
        for b in range(a, nslots):
            inside = inside + byslot[b]
            adm[a][b] = check_interval(a, b, inside, st)
    f = [[0] * (nslots + 1) for _ in range(nslots + 1)]
    f[0][0] = 1
    for e in range(1, nslots + 1):  # prefix 0..e-1
        for a in range(e):
            if adm[a][e - 1]:
                row = f[a]
                for k in range(e):
                    if row[k]:
                        f[e][k + 1] += row[k]
    return adm, f[nslots]


def compositions_count(lengths, k):
    """#ways to cut runs with given lengths into exactly k nonempty contiguous pieces in total (each run >=1)."""
    poly = {0: 1}
    for L in lengths:
        new = {}
        for t, c in poly.items():
            for j in range(1, L + 1):
                new[t + j] = new.get(t + j, 0) + c * comb(L - 1, j - 1)
        poly = new
    return poly.get(k, 0)


class Search:
    """Lockstep DFS over pools for law in {'pause','always'}; exact A constraint (A=None: no count pruning)."""

    def __init__(self, evp, st, law, A, nslots=83, cap=2_000_000, keep=1000):
        self.evp, self.st, self.law, self.A, self.N = evp, st, law, A, nslots
        self.cap, self.keep = cap, keep
        self.owner = [-1] * nslots
        self.pools = []
        self.nodes = 0
        self.capped = False
        self.survivors = []  # (pools, completion count)
        self.total = 0
        self.leaves = 0

    def walk(self, ptr, drw):
        evp, st, owner, pools, pause = self.evp, self.st, self.owner, self.pools, self.law == "pause"
        for m, ev in enumerate(evp):
            i, d = ptr[m], drw[m]
            L = len(ev)
            while i < L:
                x, y = ev[i]
                o = owner[x]
                if o < 0:
                    break
                a, b = pools[o]
                n = b - a + 1 - (1 if a <= y <= b else 0)
                idx = x - a - (1 if a <= y < x else 0)
                if pause and n == 1:
                    j = 0
                else:
                    d += 1
                    j = R(n, st[d])
                if idx != j:
                    return False
                i += 1
            ptr[m], drw[m] = i, d
        return True

    def runs(self):
        out, run = [], 0
        for o in self.owner:
            if o < 0:
                run += 1
            elif run:
                out.append(run)
                run = 0
        if run:
            out.append(run)
        return out

    def feasible(self):
        if self.A is None:
            return True
        r = self.runs()
        F = len(self.pools)
        return F + len(r) <= self.A <= F + sum(r)

    def run(self):
        ptr = [0] * len(self.evp)
        drw = [0] * len(self.evp)
        if self.walk(ptr, drw) and self.feasible():
            self.dfs(ptr, drw)
        return self

    def dfs(self, ptr, drw):
        self.nodes += 1
        if self.nodes > self.cap:
            self.capped = True
            return
        # choose blocked panel with smallest pointer
        best = None
        for m, ev in enumerate(self.evp):
            if ptr[m] < len(ev) and (best is None or ptr[m] < ptr[best]):
                best = m
        if best is None:
            self.leaves += 1
            r = self.runs()
            if self.A is None:
                cnt = 1
            else:
                cnt = compositions_count(r, self.A - len(self.pools))
            if cnt:
                self.total += cnt
                if len(self.survivors) < self.keep:
                    self.survivors.append((list(self.pools), cnt))
            return
        x, y = self.evp[best][ptr[best]]
        d = drw[best]
        owner = self.owner
        lo = x
        while lo > 0 and owner[lo - 1] < 0:
            lo -= 1
        hi = x
        while hi < self.N - 1 and owner[hi + 1] < 0:
            hi += 1
        pause = self.law == "pause"
        st = self.st
        for a in range(lo, x + 1):
            for b in range(x, hi + 1):
                n = b - a + 1 - (1 if a <= y <= b else 0)
                idx = x - a - (1 if a <= y < x else 0)
                if pause and n == 1:
                    ok = idx == 0
                else:
                    ok = idx == R(n, st[d + 1])
                if not ok:
                    continue
                pid = len(self.pools)
                self.pools.append((a, b))
                for s_ in range(a, b + 1):
                    owner[s_] = pid
                p2, d2 = list(ptr), list(drw)
                if self.feasible() and self.walk(p2, d2):
                    self.dfs(p2, d2)
                for s_ in range(a, b + 1):
                    owner[s_] = -1
                self.pools.pop()
                if self.capped:
                    return


def encode(B, pools, letters_of_pool, text_rows, s0, law, frame, c0s=None):
    """Forward encryption. pools: list of (a,b); letters_of_pool: list of letter per pool; text_rows: plaintext per panel.
    Returns ciphertext rows with framing (c0 + [66,5] for c3)."""
    lp = {L: i for i, L in enumerate(letters_of_pool)}
    out = []
    for m, text in enumerate(text_rows):
        s = s0
        row = [c0s[m] if c0s else EYE_TAIL[m]]
        prev = None
        if frame == "c3":
            row += [66, 5]
            prev = 5
        for ch in text:
            a, b = pools[lp[ch]]
            lst = [B[i] for i in range(a, b + 1) if B[i] != prev]
            if not lst:
                raise ValueError("empty")
            if law == "pause" and len(lst) == 1:
                j = 0
            else:
                s = G * s % P
                j = R(len(lst), s)
            c = lst[j]
            row.append(c)
            prev = c
        out.append(row)
    return out


def decode(B, pools, rows, s0, law, frame):
    """Decode pool-index sequences from ciphertext rows; returns (pool sequences, ok flag)."""
    pos = {c: i for i, c in enumerate(B)}
    owner = {}
    for k, (a, b) in enumerate(pools):
        for i in range(a, b + 1):
            owner[i] = k
    seqs, ok = [], True
    for row in rows:
        s = s0
        if frame == "c1":
            prev, start = None, 1
        else:
            prev, start = 5, 3
        seq = []
        for c in row[start:]:
            k = owner.get(pos[c])
            if k is None:
                ok = False
                seq.append(None)
                prev = c
                continue
            a, b = pools[k]
            lst = [B[i] for i in range(a, b + 1) if B[i] != prev]
            if law == "pause" and len(lst) == 1:
                j = 0
            else:
                s = G * s % P
                j = R(len(lst), s)
            if lst[j] != c:
                ok = False
            seq.append(k)
            prev = c
        seqs.append(seq)
    return seqs, ok
