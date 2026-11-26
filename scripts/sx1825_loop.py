"""Frozen continuation selection and accounting for the synthetic W4 experiment."""

from math import fsum

from sx1825_inputs import cut

WINDOW = 12
PERCENTILE = 0.05
MARGIN = 3
ROUNDS = 4
BASE_CPU = 360
FIRST_CPU = 150
LATER_CPU = 90
RETRY_CPU = 60
DECK_CPU = 2400
ROOT_CPU = 24
ALPHABET = 27


def score_edges(known, extension, table):
    x, y, z = known[-3:]
    context = (x * ALPHABET + y) * ALPHABET + z
    for letter in extension:
        index = context * ALPHABET + letter
        yield float(table[index])
        context = index % ALPHABET**3


def accepted_length(known, extension, table, threshold):
    """End immediately before the first low-scoring trailing window."""
    edges = list(score_edges(known, extension, table))
    length = 0
    for end in range(WINDOW, len(edges) + 1):
        mean = fsum(edges[end - WINDOW:end]) / WINDOW
        if mean < threshold:
            break
        length = end
    return max(0, length - MARGIN)


def offer(packet, projection, table, threshold, arm, answer=None):
    lines = []
    for m, (crib, letters) in enumerate(zip(packet["crib"], projection, strict=True)):
        start = cut(crib)
        if arm == "B":
            length = max(0, len(letters) - MARGIN)
        else:
            length = accepted_length(crib[:start], letters, table, threshold)
        if arm == "C":
            lines.append(tuple(answer["plaintext"][m][start:start + length]))
        else:
            lines.append(tuple(letters[:length]))
    return tuple(lines)


def add(packet, extension):
    supplied = []
    for line, extra in zip(packet["crib"], extension, strict=True):
        start = cut(line)
        if len(extra) > len(line) - start:
            raise ValueError("Extension runs past the end of the message")
        supplied.append(line[:start] + list(extra) + [None] * (len(line) - start - len(extra)))
    return packet | {"crib": supplied}


def halves(extension):
    """Back off each newly extended message in a joint conflict."""
    return tuple(line[:len(line) // 2] for line in extension)


def measurement(packet, lines, answer):
    lengths = list(map(len, lines))
    wrong = None
    if answer is not None:
        wrong = []
        for crib, letters, truth in zip(packet["crib"], lines, answer["plaintext"], strict=True):
            start = cut(crib)
            wrong.append(sum(a != b for a, b in zip(letters, truth[start:start + len(letters)], strict=True)))
    return dict(letters=sum(lengths), by_message=lengths,
                wrong=sum(wrong) if wrong is not None else None, wrong_by_message=wrong)


def supplied_hits(packet, key):
    """Count physical matches under a reset followed by the supplied letters."""
    n, sites = packet["n"], packet["sites"]
    rows = [[(old + 1) % n for old in row] for row in key["T"]]
    hits = 0
    for crib, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        deck = key["q"]
        for letter, glyph in zip(crib[:cut(crib)], glyphs):
            hits += deck[sites[letter]] == glyph
            deck = [deck[old] for old in rows[letter]]
    return hits
