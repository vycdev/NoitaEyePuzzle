"""W748 inputs, derived independently of W725's code.

Park-Miller (p = 2^31-1, multiplier 16807) from 234899046, rounded sampler
R(n) = floor(((n-1)s + floor(p/2))/p), advance before each draw.
B = D9 (deck after the first nine swaps), D (after all 82), D1 (D, cursor one more draw).
From each cursor two fresh lists 0..81 are shuffled successively (81 draws each).
Gather: new[i] = old[row[i]]; scatter: new[row[i]] = old[i].
History ids carry a leading 1 (1 = empty); push(h,b) = 2h+b if h < 2^m else 2^m + (2h+b) mod 2^m.
A letter = (rank r in 0..81, permanent bit). Emission: L = B minus previous glyph (stable),
apply the rows of the existing history bits oldest first, emit L[r].
"""
import csv
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
MIRROR = HERE / 'mirror'   # local mirror of origin/main files
if not MIRROR.exists():
    MIRROR = HERE.parents[2]   # inside the repository
P = 2**31 - 1
S0 = 234899046
NAMES = 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()
LABELS = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
COPY = list(range(29, 33)) + list(range(37, 50))   # raw c indices, E1 = W1 required
STOPS = {'D9': 9, 'D': 82, 'D1': 83}
CURSOR = {'D9': 1465118639, 'D': 278659395, 'D1': 1914101305}


def R(n, s):
    return ((n - 1) * s + P // 2) // P


def deal(stop):
    s = S0
    deck = list(range(83))
    draws = 0
    for i in range(82, 0, -1):
        if draws == min(stop, 82):
            break
        s = 16807 * s % P
        draws += 1
        j = R(i + 1, s)
        deck[i], deck[j] = deck[j], deck[i]
    if stop == 83:
        s = 16807 * s % P
        assert R(1, s) == 0
    assert deck[74:] == C0, (stop, deck[74:])
    assert s == CURSOR[{9: 'D9', 82: 'D', 83: 'D1'}[stop]]
    rows = []
    for _ in range(2):
        row = list(range(82))
        for k in range(81, 0, -1):
            s = 16807 * s % P
            j = R(k + 1, s)
            row[k], row[j] = row[j], row[k]
        rows.append(row)
    return deck, rows


def inverse(p):
    q = [0] * len(p)
    for i, v in enumerate(p):
        q[v] = i
    return q


def messages_json():
    raw = json.loads((MIRROR / 'data/derived/messages.json').read_bytes())['messages']
    return [list(raw[n]['values']) for n in NAMES]


def messages_csv():
    seqs = {n: [] for n in NAMES}
    with (MIRROR / 'data/derived/trigrams.csv').open() as f:
        for rec in csv.DictReader(f):
            row = seqs[rec['message']]
            assert int(rec['index']) == len(row)
            a, b, c = map(int, rec['digits_base5'])
            row.append((5 * a + b) * 5 + c)
    return [seqs[n] for n in NAMES]


def wires():
    a, b = messages_json(), messages_csv()
    assert a == b
    assert [w[0] for w in a] == C0
    assert all(w[1:3] == [66, 5] for w in a)
    assert [len(w) for w in a] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    assert all(x != y for w in a for x, y in zip(w, w[1:]))
    assert [k for k in range(25, 50) if a[0][k] == a[1][k]] == COPY
    return a


class Cell:
    def __init__(self, stop, direction, start, m=3):
        self.stop, self.direction, self.start, self.m = stop, direction, start, m
        self.B, raw = deal(STOPS[stop])
        self.rows = raw if direction == 'g' else [inverse(r) for r in raw]
        n = 1 << m
        maps = [None, list(range(82))]
        for j in range(2, 2 * n):
            maps.append([maps[j // 2][i] for i in self.rows[j % 2]])
        self.maps = maps                       # L'[i] = L[maps[h][i]]
        self.inv = [None] + [inverse(x) for x in maps[1:]]  # rank = inv[h][y]

    @property
    def name(self):
        return f'{self.stop}-{self.direction}-c{self.start}-m{self.m}'

    def push(self, h, b):
        n = 1 << self.m
        return 2 * h + b if h < n else n + (2 * h + b) % n

    def previous(self):
        return self.B[0] if self.start == 1 else 5

    def ys(self, wire):
        prev = self.previous()
        out = []
        for g in wire[self.start:]:
            L = [c for c in self.B if c != prev]
            out.append(L.index(g))
            prev = g
        return out


def cells(m=3):
    for stop in ('D9', 'D', 'D1'):
        for d in ('g', 's'):
            for start in (1, 3):
                yield Cell(stop, d, start, m)
