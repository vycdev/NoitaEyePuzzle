"""Independent W693 replay. Slots are stored by card. No physical deck update."""
from functools import lru_cache
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
P = 2**31 - 1
S = 234899046
IDENT = bytes(range(83))


def from_digits():
    packet = {}
    with (ROOT / 'data/derived/trigrams.csv').open(newline='') as f:
        for record in csv.DictReader(f):
            v = packet.setdefault(record['message'], [])
            assert int(record['index']) == len(v)
            a, b, c = map(int, record['digits_base5'])
            v.append((a * 5 + b) * 5 + c)
            assert v[-1] == int(record['value'])
    assert len(packet) == 9
    return [bytes(packet[side + str(i)]) for i in range(1, 6)
            for side in ('east', 'west') if i < 5 or side == 'east']


def state(t):
    return S * pow(16807, t, P) % P


def draw(t, i):
    q, rem = divmod(i * state(t), P)
    return q + (2 * rem > P)


def inverse(v):
    return bytes(sorted(range(len(v)), key=v.__getitem__))


@lru_cache(None)
def materials(stop):
    # Reverse transpositions give destination slots for the original cards.
    pos = list(IDENT)
    for t in range(stop, 0, -1):
        i = 83 - t
        j = draw(t, i)
        pos[i], pos[j] = pos[j], pos[i]
    rows = []
    for h in range(83):
        dest = list(IDENT)
        for t in range(81, 0, -1):
            i = 82 - t
            j = 1 + draw(stop + 81 * h + t, i)
            dest[i+1], dest[j] = dest[j], dest[i+1]
        rows.append(bytes(dest))
    return bytes(pos), tuple(rows)


@lru_cache(None)
def shift(move, r):
    # Given an old slot, find its slot just after putting r at zero.
    if move == 'swap':
        return bytes(r if x == 0 else 0 if x == r else x for x in IDENT)
    if move == 'extract':
        return bytes(0 if x == r else x + (x < r) for x in IDENT)
    assert move == 'cut'
    return bytes((x - r) % 83 for x in IDENT)


@lru_cache(None)
def powered(dest, visits, reverse):
    # Scatter by cycling destinations, using doubled exponents on repeat visits.
    out = bytearray([255] * len(dest))
    for j in range(len(dest)):
        if out[j] != 255:
            continue
        cycle = [j]
        while dest[cycle[-1]] != j:
            cycle.append(dest[cycle[-1]])
        delta = (-1 if reverse else 1) * pow(2, visits, len(cycle))
        for k, x in enumerate(cycle):
            out[x] = cycle[(k + delta) % len(cycle)]
    return bytes(out)


def stream(key, frame, events, encrypt, custom=None):
    """Return rank or glyph stream up to first top error and final card positions."""
    pos, rows = materials(key.stop) if custom is None else custom
    index = pos if key.order == 'deck' else IDENT
    if key.init == 'frame':
        pos = pos.translate(shift('swap', pos[frame[-1]]).ljust(256, b'\xff'))
    if key.order == 'framed':
        index = pos
    count = [0] * 83
    result = bytearray()
    for e in events:
        if encrypt:
            r = e
            g = pos.index(r)
        else:
            g = e
            r = pos[g]
        if not r:
            break
        result.append(g if encrypt else r)
        selector = r if key.selector == 'rank' else g
        row = rows[index[selector]]
        scatter = powered(row, count[selector], key.direction == 'inverse')
        pos = pos.translate(shift(key.move, r).ljust(256, b'\xff')).translate(scatter.ljust(256, b'\xff'))
        if key.evolve == 'square':
            count[selector] += 1
        assert pos[g] == 0
    return bytes(result), pos
