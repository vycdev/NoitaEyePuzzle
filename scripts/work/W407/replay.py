"""Independent clock formula and physical readback for the W407 offers."""

import re
from itertools import accumulate
from string import ascii_uppercase

from work.W304.replay import physical_bodies, source_rings


def source(path):
    titles, alphabet, _ = source_rings(path)
    row, = [line for line in path.read_text(encoding="utf-8").splitlines()
            if line.startswith("| F2213-55 |")]
    match = re.search(r', with "([^"]+)" at 34\b', row)
    assert match
    return tuple(titles), alphabet, match[1]


def phases(titles, exception, count, repeat, length):
    def ranks(title):
        return [ascii_uppercase.index(letter) + 1
                for letter in re.findall("[A-Z]", title.upper())]

    steps = [ranks(title)[0] for title in titles]
    prefix = [0, *accumulate(steps)]
    amount = sum(ranks(exception))
    interrupts = () if count is None else range(
        count, length if repeat else min(length, count + 1), 35
    )
    trace = []
    for cell in range(length + 1):
        cycles, tail = divmod(cell, len(steps))
        normal = cycles * prefix[-1] + prefix[tail]
        correction = sum(amount - steps[t % len(steps)] for t in interrupts if t < cell)
        trace.append((normal + correction) % 83)
    return tuple(trace)


def encode(text, alphabet, labels, trace, frame):
    wire = [frame, 66]
    for cell, character in enumerate(text):
        shift = trace[cell]
        rotated_labels = labels[shift:] + labels[:shift]
        wire.append(rotated_labels[alphabet.index(character)])
    return tuple(wire)


def rows_from_wire(wire, lengths):
    """Unpack paired trigrams into top and bottom triples, including a partial pair."""
    cursor = iter(wire)
    rows = []

    def pull():
        return divmod(next(cursor), 25)

    for width_top, width_bottom in zip(lengths[::2], lengths[1::2]):
        assert width_top % 3 in (0, 2)
        assert width_bottom == width_top - (width_top % 3 == 2)
        top, bottom = [], []
        for _ in range(width_top // 3):
            a, rest = pull()
            b, c = divmod(rest, 5)
            d, rest = pull()
            e, f = divmod(rest, 5)
            top.extend((a, b, f))
            bottom.extend((c, e, d))
        if width_top % 3 == 2:
            a, rest = pull()
            b, c = divmod(rest, 5)
            top.extend((a, b))
            bottom.append(c)
        assert (len(top), len(bottom)) == (width_top, width_bottom)
        rows.extend((top, bottom))
    assert next(cursor, None) is None
    return rows
