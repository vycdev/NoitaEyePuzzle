"""Independent forward and inverse routes. All rows are payloads."""
from itertools import accumulate
from functools import lru_cache


@lru_cache(None)
def transitions(setting):
    word, direction, sign, driver = setting
    offsets = [sign * (' ABCDEFGHIJKLMNOPQRSTUVWXYZ'.index(c)) for c in word[::direction]]
    ticks = []
    for t in range(83):
        rows = []
        for i, shift in enumerate(offsets):
            row = [None] * 83
            for x in range(83):
                y = (t + shift + x) % 83
                assert row[y] is None
                step = x if driver == 'x' else y
                row[y] = (x, (i + step + 1) % len(word))
            rows.append(row)
        ticks.append(rows)
    return ticks


def inverse(setting, wire):
    table = transitions(setting)
    path, source = [0], []
    for t, rank in enumerate(wire):
        letter, after = table[t % 83][path[-1]][rank]
        source.append(letter)
        path.append(after)
    return source, path


def forward(setting, source):
    word, direction, sign, driver = setting
    key = [ord(c)-64 for c in word]
    out = []
    if driver == 'x':
        sums = accumulate(source, initial=0)
    else:
        def previous():
            yield 0
            for j in range(len(source)):
                yield out[j]
        sums = accumulate(previous())
    for tick, (x, total) in enumerate(zip(source, sums)):
        slot = (total + tick) % len(key)
        letter = key[slot if direction == 1 else -1-slot]
        out.append((tick + x + sign * letter) % 83)
    return out
