"""Independent explicit pairing, source clocks, and null checks for W138."""

from collections import Counter
from itertools import accumulate


def explicit_rows(display):
    """Return all rows as rank -> displayed glyph, using explicit swaps."""
    left = display[:41]
    right = display[41:82]
    reverse_right = right[:1] + right[:0:-1]
    result = []
    for phase in range(41):
        partners = reverse_right[-phase:] + reverse_right[:-phase]
        glyphs = dict(enumerate(partners))
        glyphs.update((41 + right.index(glyph), left[index])
                      for index, glyph in enumerate(partners))
        glyphs[82] = display[82]
        result.append(tuple(glyphs[rank] for rank in range(83)))
    return tuple(result)


def source_phases(text, clock):
    """Calculate rows from plaintext runs without the decoder's update loop."""
    if clock == "advance":
        return tuple(index % 41 for index in range(len(text) + 1))
    if clock == "hold":
        return tuple(n % 41 for n in accumulate((c != " " for c in text), initial=0))
    assert clock == "reset"
    words = text.split(" ")
    rows = []
    for word in words[:-1]:
        rows.extend(index % 41 for index in range(len(word) + 1))
    rows.extend(index % 41 for index in range(len(words[-1]) + 1))
    return tuple(rows)


def encode(text, rows, alphabet, clock):
    phases = source_phases(text, clock)
    return tuple(rows[q][alphabet.index(char)] for char, q in zip(text, phases)), phases


def verify_null(parent, draw, family, divider):
    assert draw != parent
    for original, candidate in zip(parent, draw):
        assert tuple(sorted(original)) == tuple(sorted(candidate))
        assert not any(a == b for a, b in zip(candidate, candidate[1:]))
        if family == "prefix":
            assert candidate[:24] == original[:24]
            continue
        assert family == "rotation"
        cuts = [index for index, glyph in enumerate(original) if glyph == divider]
        assert cuts == [index for index, glyph in enumerate(candidate) if glyph == divider]
        boundaries = [-1, *cuts, len(original)]
        for begin, end in zip(boundaries, boundaries[1:]):
            before = original[begin + 1:end]
            after = candidate[begin + 1:end]
            if before:
                assert Counter(before) == Counter(after)
                doubled = before + before
                assert any(after == doubled[offset:offset + len(before)]
                           for offset in range(len(before)))
            else:
                assert not after
