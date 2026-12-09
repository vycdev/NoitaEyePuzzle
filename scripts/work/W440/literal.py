"""Independent circular-list encoder and carrier replay for W440."""

from functools import lru_cache

from work.W417.replay import base5_digits, physical_replay, read_physical, target_rows


ALPHABET = ("ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ " + "!\"#$%&'()*+,-./0123456789:;<=>?@[\\]^_`abcdefghijklmno")


@lru_cache(maxsize=None)
def circular_order(width, counts, direction, phase):
    remaining = list(range(width))
    if direction == -1:
        remaining[1:] = remaining[:0:-1]
    emitted = []
    while remaining:
        count = counts[phase % len(counts)]
        for _ in range(count - 1):
            remaining.append(remaining.pop(0))
        emitted.append(remaining.pop(0))
        phase += 1
    return tuple(emitted)


def forward(text, widths, counts, direction, carry, chart, frame, inverse=False, phase=0):
    wire = list(frame)
    start = 0
    for width in widths:
        order = circular_order(width, counts, direction, phase + (start if carry else 0))
        segment = text[start:start + width]
        assert len(segment) == width
        if inverse:
            emitted = [None] * width
            for character, destination in zip(segment, order):
                emitted[destination] = chart[ALPHABET.index(character)]
            wire.extend(emitted)
        else:
            wire.extend(chart[ALPHABET.index(segment[source])] for source in order)
        start += width
    assert start == len(text)
    return tuple(wire)
