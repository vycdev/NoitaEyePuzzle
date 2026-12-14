"""W691 implementation A: sequential poro FastRandom stream, gather-based GAK/XGAK decoders.
Run from the folder holding messages.json, trigrams.csv and deck.json (copies of the repository files)."""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = os.environ.get("W691_DATA", os.path.join(HERE, "..", "gen"))
S = 234899046
P = 2147483647
N = 83
C0 = [50, 80, 36, 76, 63, 34, 27, 77, 33]
NAMES = "east1 west1 east2 west2 east3 west3 east4 west4 east5".split()
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
SEEDS = {"S": S, "Sx12": S ^ 12}          # 2012 b18bd501: g_seed = seed; 2013 d8290a6b: g_seed = seed ^ 13 - 1
DECKS = ("D", "D9")
MACHINES = ("gak", "pos", "site", "gakfresh")
GENS = ("desc1", "desc2", "asc1", "asc2")
STARTS = (1, 3)
ALPHABETS = {
    "EN_space_last": "ABCDEFGHIJKLMNOPQRSTUVWXYZ ",
    "EN_space_first": " ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    "FI_space_last": "ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ ",
    "FI_space_first": " ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ",
}


def load_wires():
    msg = json.load(open(os.path.join(DATA, "messages.json"), encoding="utf-8"))["messages"]
    wires = [list(msg[n]["values"]) for n in NAMES]
    rows = [[] for _ in NAMES]
    with open(os.path.join(DATA, "trigrams.csv"), encoding="utf-8") as f:
        for row in csv.DictReader(f):
            k = NAMES.index(row["message"])
            assert int(row["index"]) == len(rows[k])
            v = int(row["value"])
            assert v == int(row["digits_base5"], 5) and 0 <= v < N
            rows[k].append(v)
    assert wires == rows, "messages.json and trigrams.csv disagree"
    assert [w[0] for w in wires] == C0
    assert [len(w) for w in wires] == [99, 103, 118, 102, 137, 124, 119, 120, 114]
    return wires


def pm_deal(stop=82):
    """Posted rounded descending shuffle; stop = number of swaps performed (9 or 82)."""
    s = S
    d = list(range(N))
    for i in range(82, 82 - stop, -1):
        s = 16807 * s % P
        j = (i * s + P // 2) // P
        d[i], d[j] = d[j], d[i]
    return d, s


class FastRand:
    """poro fastrand(): g = 214013*g + 2531011 on 32-bit int, return bits 16..30."""
    def __init__(self, seed):
        self.g = seed & 0xFFFFFFFF
        self.count = 0

    def next(self):
        self.g = (214013 * self.g + 2531011) & 0xFFFFFFFF
        self.count += 1
        return (self.g >> 16) & 0x7FFF

    def rand(self, lo, hi):           # FastRandom(low, high): inclusive modulo
        return self.next() % (hi - lo + 1) + lo


def gen(lst, rng, kind):
    """In-place permutation of a copy of lst."""
    a = list(lst)
    n = len(a)
    passes = 2 if kind.endswith("2") else 1
    for _ in range(passes):
        if kind.startswith("desc"):
            for i in range(n - 1, 0, -1):
                j = rng.rand(0, i)
                a[i], a[j] = a[j], a[i]
        else:
            for i in range(1, n):
                j = rng.rand(0, i)
                a[i], a[j] = a[j], a[i]
    return a


def build_bank(machine, kind, rng):
    if machine == "gak":
        return [0] + gen(range(1, N), rng, kind)
    if machine == "pos":
        return [[r] + gen([a for a in range(N) if a != r], rng, kind) for r in range(N)]
    if machine == "site":
        qs = [list(range(N))]
        for s in gen(range(1, N), rng, kind):
            q = gen(range(N), rng, kind)
            j = q.index(s)
            q[0], q[j] = q[j], q[0]
            qs.append(q)
        return qs
    if machine == "gakfresh":
        return None
    raise ValueError(machine)


def decode_panel(machine, kind, bank, deck0, cipher, seed):
    deck = list(deck0)
    ranks = []
    if machine == "site":
        ordinal = {q[0]: k for k, q in enumerate(bank)}
        assert len(ordinal) == N
    rng = FastRand(seed) if machine == "gakfresh" else None
    for c in cipher:
        r = deck.index(c)
        if machine == "gak":
            ranks.append(r)
            deck[0], deck[r] = deck[r], deck[0]
            deck = [deck[q] for q in bank]
        elif machine == "pos":
            ranks.append(r)
            deck = [deck[q] for q in bank[r]]
        elif machine == "site":
            k = ordinal[r]
            ranks.append(k)
            deck = [deck[q] for q in bank[k]]
        else:
            ranks.append(r)
            deck[0], deck[r] = deck[r], deck[0]
            Q = [0] + gen(range(1, N), rng, kind)
            deck = [deck[q] for q in Q]
        assert deck[0] == c
    return ranks


def decode_setting(deckname, seedname, machine, kind, start, wires, decks):
    seed = SEEDS[seedname]
    bank = build_bank(machine, kind, FastRand(seed))
    return [decode_panel(machine, kind, bank, decks[deckname], w[start:], seed) for w in wires]


def settings():
    for deckname in DECKS:
        for seedname in SEEDS:
            for machine in MACHINES:
                for kind in GENS:
                    for start in STARTS:
                        yield deckname, seedname, machine, kind, start
