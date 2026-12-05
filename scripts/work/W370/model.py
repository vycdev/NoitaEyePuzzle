"""Streaming inverse for W370's nine literal declarations."""

from itertools import product
from string import ascii_uppercase

FIELD = 83
LANES = 5
INDICATOR = 66
ORDINARY = ascii_uppercase + "ÅÄÖ "
ALPHABET = (ORDINARY + "".join(chr(i) for i in range(32, 127) if chr(i) not in ORDINARY))[:FIELD]
RANK = {c: i for i, c in enumerate(ALPHABET)}
SEEDS = ("GOLDRADIOACTIVE", "HOHTAVAKULTA", "RADIOAKTIIVINENKULTA")
ARMS = ("plaintext", "frozen", "ciphertext")
MENU = tuple(product(SEEDS, ARMS))


def chart_for(seed, sorted_glyphs):
    assert len(sorted_glyphs) == FIELD and tuple(sorted(set(sorted_glyphs))) == tuple(sorted_glyphs)
    preferred = tuple(dict.fromkeys(RANK[c] for c in seed))
    ranks = preferred + tuple(i for i in range(FIELD) if i not in preferred)
    return tuple(sorted_glyphs[i] for i in ranks)


def decode(body, seed, arm, sorted_glyphs):
    if not body or body[0] != INDICATOR:
        raise ValueError("Expected external 66 at canonical body index zero")
    if arm not in ARMS:
        raise ValueError(f"Unknown arm {arm}")
    inverse = {glyph: q for q, glyph in enumerate(chart_for(seed, sorted_glyphs))}
    registers = [RANK[c] for c in seed[:LANES]]
    decoded = []
    for t, glyph in enumerate(body[1:]):
        lane = t % LANES
        q = inverse[glyph]
        p = (q - registers[lane]) % FIELD
        decoded.append(ALPHABET[p])
        if arm == "plaintext":
            registers[lane] = (registers[lane] + p + 1) % FIELD
        elif arm == "ciphertext":
            registers[lane] = (registers[lane] + q + 1) % FIELD
    return "".join(decoded)
