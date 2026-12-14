"""Reference by individual character, including a separate shuffle and input route."""
import csv
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P = 2**31 - 1
S = 234899046


def rows():
    names = [side + str(i) for i in range(1, 6)
             for side in ["east", "west"] if i < 5 or side == "east"]
    data = {n: [] for n in names}
    with (ROOT / "data/derived/trigrams.csv").open() as f:
        for record in csv.DictReader(f):
            v = data[record["message"]]
            assert len(v) == int(record["index"])
            a, b, c = map(int, record["digits_base5"])
            value = (5*a+b)*5+c
            assert value == int(record["value"]) and 0 <= value < 83
            v.append(value)
    return list(data.values())


def state(t):
    return S * pow(16807, t, P) % P


def bucket(s, mode):
    if mode == "R":
        return round(82*s/P)  # odd p: nearest half is >= 1/(2p) away
    assert mode == "F"
    return int(83*s/P)


def deck(n):
    pos = list(range(83))
    for t in range(1, n+1):
        a = 83-t
        b = round(a*state(t)/P)
        i, j = pos.index(a), pos.index(b)
        pos[i], pos[j] = b, a
    return [pos.index(i) for i in range(83)]


class Stream:
    def __init__(self, n, mode, mapped):
        self.cards = deck(n) if mapped else list(range(83))
        self.n, self.mode = n, mode

    def __getitem__(self, i):
        return self.cards[bucket(state(self.n+1+i), self.mode)]


def emit(tape, cursor, prev, x, rule, limit=4096):
    stop = cursor + limit
    if rule == "raw":
        cursor += x
        x = 0
    used = []
    while cursor < stop:
        symbol = tape[cursor]
        if symbol is None:
            return None
        cursor += 1
        if symbol == prev or (rule == "distinct" and symbol in used):
            continue
        if not x:
            return symbol, cursor
        x -= 1
        used.append(symbol)
    raise OverflowError("event")


def encode(tape, prev, word, rule):
    cursor, out = 0, []
    for x in word:
        pair = emit(tape, cursor, prev, x, rule)
        if pair is None:
            return None
        prev, cursor = pair
        out.append(prev)
    return tuple(out), cursor


def audit(g, tape, prev, body, width, rule):
    assert not g.reason
    ways = Counter({0: 1})
    n = 0
    for t, label in enumerate(body):
        layer = Counter()
        assert ways == g.front[t] and set(g.edges[t]) == set(ways)
        for i in ways:
            hits = []
            for x in range(width):
                card, stop = emit(tape, i, prev, x, rule)
                n += 1
                if card == label:
                    layer[stop] += ways[i]
                    hits.append((x, stop))
            assert hits == g.edges[t][i]
        assert layer == g.front[t+1]
        prev, ways = label, layer
        if not ways:
            break
    assert sum(ways.values()) == g.count
    return n


def replay(framed, words, start, n, mode, mapped, rule, alpha):
    cards = deck(n)
    for m, (row, word) in enumerate(zip(framed, words)):
        # c0 dealt, any other metadata copied unchanged.
        prefix = [cards[74+m]] + list(row[1:start])
        plain = [alpha.index(c) for c in word]
        body, _ = encode(Stream(n, mode, mapped), prefix[-1], plain, rule)
        assert prefix+list(body) == list(row)
    assert len(framed) == len(words) == 9
