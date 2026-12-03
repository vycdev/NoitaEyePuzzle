"""Forward rank encoder, independent of W079's decoder and menu construction."""

from itertools import cycle
from string import ascii_uppercase


ALPHABET = ascii_uppercase + "ÅÄÖ " + "".join(
    chr(value) for value in range(33, 127) if chr(value) not in ascii_uppercase
)[:53]


def encode(text, setting, chart, prefix=()):
    spelling = (12, 6, 8, 2, 10)
    with_a = (12, 0, 6, 8, 2, 10)
    if setting == "recorded":
        clock, feedback = spelling, with_a
    elif setting == "swapped":
        clock, feedback = with_a, spelling
    elif setting == "clock-only":
        clock, feedback = spelling, None
    else:
        raise ValueError(f"Unknown setting {setting!r}")

    rank = 0
    encoded = list(prefix)
    for letter, outer, inner in zip(text, cycle(clock), cycle(with_a)):
        if feedback is not None:
            inner = feedback[rank % len(feedback)]
        rank = (ALPHABET.index(letter) + outer + inner) % len(ALPHABET)
        encoded.append(chart[rank])
    return encoded
