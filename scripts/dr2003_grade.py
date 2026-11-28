"""Independent physical-card grading for the dr2003-v1 puzzle sheets."""

from functools import cache
from math import log2

import numpy as np
from scipy.optimize import linear_sum_assignment

from cd1917_intake import encode as replay_encrypt
from el1774_model import universal_no_double
from fm1577_common import decrypt as replay_decrypt
from ft1578_runtime import ROOT
from nj1775_model import separated
from sz1996_practice import N, SPACE, digest

WORK = ROOT / "results/deckrepair_2003_20261128/generated"
LETTERS, ALPHABET = 27, 28
BLANK = BEGIN = 27
CELLS, WIDTH = 1027, 16
IDENTITY = list(range(N))


def model_path(language):
    return WORK / f"{language}.lm"


@cache
def python_table(language):
    raw = model_path(language).read_bytes()
    return np.frombuffer(raw, count=(ALPHABET**3)*LETTERS, dtype="<f4").reshape(-1, LETTERS)


def score(text, language):
    table = python_table(language)
    total = 0.0
    for body in text:
        history = [BEGIN] * 3
        for letter in body:
            if letter == BLANK:
                total -= log2(LETTERS)
                history = [BEGIN] * 3
            else:
                i, j, k = history
                total += float(table[(i * ALPHABET + j) * ALPHABET + k, letter])
                history = [j, k, letter]
    return total


def split(values, bodies):
    text, start = [], 0
    for body in bodies:
        stop = start + len(body)
        text.append(values[start:stop])
        start = stop
    assert len(values) == start
    return text


def q_to_physical(reset, advance):
    inverse = pow(advance, -1, N)
    return [reset[p * inverse % N] for p in range(N)]


def q_from_physical(key):
    return [key["physical"][p * key["advance"] % N] for p in range(N)]


def make_key(reset, advance, sites, row):
    return dict(physical=q_to_physical(reset, advance), advance=advance, sites=list(sites), row=row)


def legal(key):
    return (sorted(key["physical"]) == IDENTITY and 0 < key["advance"] < N
            and len(key["sites"]) == LETTERS and separated(key["sites"], N)
            and all(0 <= p < N for p in key["sites"]) and sorted(key["row"]) == IDENTITY
            and sum(p != q for p, q in enumerate(key["row"])) == WIDTH
            and universal_no_double(key["row"], SPACE, key["sites"]))


def manual_trace(glyphs, key):
    """Physical-card array replay, retaining blank spots for diagnostic grades."""
    assert legal(key)
    n, advance, move = N, key["advance"], key["row"]
    inverse = pow(advance, -1, n)
    sites = {advance * p % n: a for a, p in enumerate(key["sites"])}
    result, read_sites = [], []
    for body in glyphs:
        deck = key["physical"].copy()
        line, used = [], []
        for glyph in body:
            position = deck.index(glyph)
            letter = sites.get(position, BLANK)
            line.append(letter)
            used.append(position * inverse % n)
            advanced = deck[advance:] + deck[:advance]
            if letter == SPACE:
                deck = advanced.copy()
                for dst, src in enumerate(move):
                    deck[dst * advance % n] = advanced[src * advance % n]
            else:
                deck = advanced
        result.append(line)
        read_sites.append(used)
    return result, read_sites


def replay(glyphs, key, plain):
    assert all(BLANK not in line for line in plain)
    rows = [IDENTITY] * SPACE + [key["row"]]
    q = q_from_physical(key)
    assert replay_decrypt(glyphs, q, rows, key["sites"]) == plain
    assert replay_encrypt(key["sites"], q, rows, plain) == glyphs
    # Additionally follow every emitted glyph through the inverse dependency path.
    for body, text in zip(glyphs, plain, strict=True):
        spaces = []
        for t, (g, letter) in enumerate(zip(body, text, strict=True)):
            position = key["sites"][letter]
            end = t
            for u in reversed(spaces):
                position = (key["row"][(position + end - u - 1) % N] + 1) % N
                end = u
            assert q[(position + end) % N] == g
            if letter == SPACE:
                spaces.append(t)


def match_count(a, b):
    return sum(x == y for x, y in zip(a, b, strict=True))


def aligned_reset(reset, truth):
    shift = max(range(N), key=lambda k: sum(reset[i] == truth[(i + k) % N] for i in range(N)))
    return [reset[(i - shift) % N] for i in range(N)], shift


def comparison(deck, start, truth, align):
    if align:
        deck, shift = aligned_reset(deck, truth)
    else:
        shift = 0
    return dict(positions=match_count(deck, truth), rotation=shift,
                corrected=sum(a != c and b == c for a, b, c in zip(start, deck, truth, strict=True)),
                displaced=sum(a == c and b != c for a, b, c in zip(start, deck, truth, strict=True)))


def equivalent_names(glyphs, key, projected, truth):
    """Maximize agreements over a single bijection fixing the distinguished space."""
    counts = np.zeros((SPACE, SPACE), dtype=np.int32)
    for body, reference in zip(projected, truth, strict=True):
        for recovered, expected in zip(body, reference, strict=True):
            if recovered < SPACE and expected < SPACE:
                counts[recovered, expected] += 1
    old_names, new_names = linear_sum_assignment(counts, maximize=True)
    rename = {int(old): int(new) for old, new in zip(old_names, new_names, strict=True)}
    rename[SPACE] = SPACE
    aligned = [[rename[a] for a in body] for body in projected]
    sites = key["sites"].copy()
    for old, new in rename.items():
        sites[new] = key["sites"][old]
    renamed_key = dict(key, sites=sites)
    assert legal(renamed_key)
    replay(glyphs, renamed_key, aligned)
    return sum(match_count(a, b) for a, b in zip(aligned, truth, strict=True)), rename


def evaluate_candidate(glyphs, candidate, language, answer, packet):
    key = candidate["key"]
    projected, _ = manual_trace(glyphs, key)
    assert sum(c != BLANK for row in projected for c in row) == candidate["coverage"]
    assert abs(score(projected, language) - candidate["model_bits"]) < 1e-6
    exact = candidate["coverage"] == CELLS
    if exact:
        replay(glyphs, key, projected)
    output = dict(coverage=candidate["coverage"], model_bits=candidate["model_bits"],
                  legal_exact_replay=exact, plaintext_sha256=digest(projected), key_sha256=digest(key))
    if answer["role"] == "plant":
        truth = answer["plain"]
        named = sum(match_count(a, b) for a, b in zip(projected, truth, strict=True))
        output["correct_named_chars"] = named
        if exact:
            aligned, bijection = equivalent_names(glyphs, key, projected, truth)
            output.update(correct_after_equivalent_renaming=aligned, name_bijection=bijection)
        start, target = q_from_physical(packet), q_from_physical(answer["key"])
        output["deck"] = comparison(q_from_physical(key), start, target, packet["mode"] == 2)
    return output, projected


def audit_advance_residues(glyphs, key, text):
    """Enumerate the scale gauge once for the chosen unit-advance candidate."""
    unit = q_from_physical(key)
    valid = []
    for advance in range(N):
        if not advance:
            continue  # Zero cannot advance around the ring.
        representative = make_key(unit, advance, key["sites"], key["row"])
        assert legal(representative) and q_from_physical(representative) == unit
        assert manual_trace(glyphs, representative)[0] == text
        valid.append(advance)
    return dict(residues_examined=N, legal_representatives=len(valid), selected_advance=key["advance"])
