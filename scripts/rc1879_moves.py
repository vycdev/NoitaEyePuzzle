"""Exact single-row recall and replay grades for the supplied-letter puzzle."""

from collections import defaultdict
from itertools import combinations, permutations
from random import Random

from if1878_floor import physical, row_legal, shape
from wr1784_rule import bans


def row_grades(packet, truth, rows):
    """Hold the original reset, text and all the other rows for each replay."""
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    equivalent, wrong = [], []
    for letter, row in enumerate(rows):
        if row == truth["T"][letter]:
            continue
        if equivalent_row(packet, truth, letter, row, observed[letter]):
            equivalent.append(letter)
        else:
            wrong.append(letter)
    return dict(raw_wrong=len(equivalent) + len(wrong), truly_wrong=len(wrong),
                equivalent_letters=equivalent, wrong_letters=wrong)


def equivalent_row(packet, truth, letter, row, observed):
    if not row_legal(row, letter, packet["sites"], packet["n"], observed):
        return False
    rows = truth["T"].copy()
    rows[letter] = list(row)
    n, sites = packet["n"], packet["sites"]
    steps = [move_steps(move, n) for move in rows]
    for text, cipher in zip(truth["plaintext"], packet["ciphertext"], strict=True):
        deck = truth["q"]
        for x, glyph in zip(text, cipher, strict=True):
            if deck[sites[x]] != glyph:
                return False
            shifted = deck[1:] + deck[:1]
            for dest, source in steps[x]:
                shifted[dest] = deck[source]
            deck = shifted
    try:
        physical(packet, truth | {"T": rows}, frozen_law=False)
    except AssertionError:
        return False
    return True


def key_grade(packet, truth, key):
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    if not all(shape(row) and row_legal(row, x, packet["sites"], packet["n"], observed[x])
               for x, row in enumerate(key["T"])):
        return dict(status="wrong key", reason="move rule")
    try:
        replay = physical(packet, key, frozen_law=False)
    except AssertionError:
        return dict(status="wrong key", reason="physical replay")
    if truth is None:
        return dict(status="key found", replay=replay)
    edits = [[m, t] for m, (actual, expected) in enumerate(zip(
        key["plaintext"], truth["plaintext"], strict=True))
        for t, (x, y) in enumerate(zip(actual, expected, strict=True)) if x != y]
    correct = replay["letters"] - len(edits)
    exact = correct * 100 >= 98 * replay["letters"]
    return dict(status=("exact key" if key == truth else
                        "equivalence-class key" if exact else "wrong key"),
                correct_letters=correct, certified_difference_positions=edits,
                replay=replay, **row_grades(packet, truth, key["T"]))


def prefix_messages(packet):
    result = []
    for letters, glyphs in zip(packet["crib"], packet["ciphertext"], strict=True):
        stop = next((i for i, x in enumerate(letters) if x is None), len(letters))
        assert all(x is None for x in letters[stop:])
        result.append(list(zip(letters[:stop], glyphs[:stop], strict=True)))
    return result


def move_steps(row, n):
    return tuple((site, (old + 1) % n) for site, old in enumerate(row) if site != old)


def fits_prefix(messages, names, readers, steps, n):
    """Test the existence of a common reset permutation for these prefixes."""
    by_slot, by_glyph = [-1] * n, [-1] * n
    for slot, glyph in names:
        if by_slot[slot] not in (-1, glyph) or by_glyph[glyph] not in (-1, slot):
            return False
        by_slot[slot], by_glyph[glyph] = glyph, slot
    for message in messages:
        deck = list(range(n))
        for x, glyph in message:
            slot = deck[readers[x]]
            if by_slot[slot] not in (-1, glyph) or by_glyph[glyph] not in (-1, slot):
                return False
            by_slot[slot], by_glyph[glyph] = glyph, slot
            shifted = deck[1:] + deck[:1]
            for dest, source in steps[x]:
                shifted[dest] = deck[source]
            deck = shifted
    return True


def support_requirements(messages, names, readers, steps, letter, n):
    """Every conflict on the identity trace must touch a changed row site."""
    by_slot, by_glyph = defaultdict(list), defaultdict(list)
    clauses = set()

    def observe(slot, glyph, touched):
        clauses.update(touched | mask for g, mask in by_slot[slot] if g != glyph)
        clauses.update(touched | mask for s, mask in by_glyph[glyph] if s != slot)
        by_slot[slot].append((glyph, touched))
        by_glyph[glyph].append((slot, touched))
        return 0 not in clauses

    for slot, glyph in names:
        if not observe(slot, glyph, 0):
            return [0]
    for message in messages:
        deck, paths = list(range(n)), [0] * n
        for x, glyph in message:
            site = readers[x]
            if not observe(deck[site], glyph, paths[site]):
                return [0]
            shifted, visited = deck[1:] + deck[:1], paths[1:] + paths[:1]
            if x == letter:
                visited = [mask | (1 << dest) for dest, mask in enumerate(visited)]
            for dest, source in steps[x]:
                shifted[dest], visited[dest] = deck[source], paths[source]
            deck, paths = shifted, visited
    minimal = []
    for mask in sorted(clauses, key=lambda value: (value.bit_count(), value)):
        if not any(mask & smaller == smaller for smaller in minimal):
            minimal.append(mask)
    return minimal


def covering_supports(clauses, n):
    """Enumerate supports of size zero, three or four meeting all requirements."""
    seen, yielded = set(), set()

    def visit(mask, indices):
        if mask in seen:
            return
        seen.add(mask)
        unmet = next((clause for clause in clauses if not clause & mask), None)
        if unmet is None:
            outside = [i for i in range(n) if not mask & (1 << i)]
            for size in (0, 3, 4):
                if size < len(indices):
                    continue
                for extra in combinations(outside, size - len(indices)):
                    support = tuple(sorted(indices + extra))
                    if support not in yielded:
                        yielded.add(support)
                        yield support
        elif len(indices) < 4:
            while unmet:
                bit = unmet & -unmet
                yield from visit(mask | bit, indices + (bit.bit_length() - 1,))
                unmet ^= bit

    yield from visit(0, ())


def legal_sources(support):
    if len(support) == 3:
        a, b, c = support
        yield b, c, a
        yield c, a, b
    elif len(support) == 4:
        a, b, c, d = support
        yield b, a, d, c
        yield c, d, a, b
        yield d, c, b, a
    else:
        yield ()


def fitting_rows(packet, schedule, letter, check=lambda: None):
    """Hold every other move fixed and return every legal fitting replacement."""
    n, readers = packet["n"], packet["sites"]
    observed = bans(packet["crib"], packet["ciphertext"], packet["a"])
    fixed = dict(packet["moves"])
    if any(x != letter and schedule[x] != row for x, row in fixed.items()):
        return []
    if any(x != letter and (not shape(row) or not row_legal(row, x, readers, n, observed[x]))
           for x, row in enumerate(schedule)):
        return []
    steps = [move_steps(row, n) for row in schedule]
    messages, names = prefix_messages(packet), packet["names"]
    if letter in fixed or letter == 0:
        only = fixed.get(letter, list(range(n)))
        steps[letter] = move_steps(only, n)
        return [tuple(only)] if (shape(only) and row_legal(only, letter, readers, n, observed[letter])
                                and fits_prefix(messages, names, readers, steps, n)) else []

    steps[letter] = ()
    clauses = support_requirements(messages, names, readers, steps, letter, n)
    forbidden = {readers[x] for x in observed[letter]}
    self_source = (readers[letter] - 1) % n
    solutions = []
    for index, support in enumerate(covering_supports(clauses, n)):
        if index % 1024 == 0:
            check()
        for sources in legal_sources(support):
            moves = dict(zip(support, sources, strict=True))
            if any(moves.get(dest, dest) == self_source for dest in forbidden):
                continue
            steps[letter] = tuple((dest, (src + 1) % n) for dest, src in moves.items())
            if fits_prefix(messages, names, readers, steps, n):
                row = list(range(n))
                for dest, src in moves.items():
                    row[dest] = src
                solutions.append(tuple(row))
    return sorted(solutions)


def exhaustive_rows(packet, schedule, letter):
    """Independent toy reference: all support permutations and literal reset binding."""
    n, readers = packet["n"], packet["sites"]
    identity = tuple(range(n))
    for k in (0, 3, 4) if letter else (0,):
        for moved in combinations(identity, k):
            for order in permutations(moved):
                row = list(identity)
                for i, j in zip(moved, order, strict=True):
                    row[i] = j
                if any(row[i] == i for i in moved):
                    continue
                if k == 4 and any(row[row[i]] != i for i in moved):
                    continue
                moves = schedule.copy()
                moves[letter] = row
                if any(moves[x] != fixed for x, fixed in packet["moves"]):
                    continue
                observations = list(map(tuple, packet["names"]))
                for message in prefix_messages(packet):
                    deck = list(identity)
                    for x, glyph in message:
                        observations.append((deck[readers[x]], glyph))
                        deck = [deck[(old + 1) % n] for old in moves[x]]
                if len(set(observations)) == len(dict(observations)) == len(
                        {glyph for _, glyph in observations}):
                    yield tuple(row)


def toys():
    from fm1577_common import encrypt

    controls = []
    for i in range(25):
        rng = Random(18790000 + i)
        n = 9 + i % 5
        sites = [0, 2, 4]
        q = rng.sample(range(n), n)
        triangle = list(range(n))
        u, v, w = rng.sample(range(n), 3)
        triangle[u], triangle[v], triangle[w] = v, w, u
        swap_pair = list(range(n))
        a, b, c, d = rng.sample(range(n), 4)
        swap_pair[a], swap_pair[b], swap_pair[c], swap_pair[d] = b, a, d, c
        rows = [list(range(n)), triangle, swap_pair]
        text = [[rng.randrange(3) for _ in range(length)] for length in (9, 12, 15)]
        packet = dict(n=n, a=3, sites=sites, names=[[0, q[0]]] if i % 2 == 0 else [],
                      moves=[[0, rows[0]]], ciphertext=encrypt(text, q, rows, sites),
                      crib=[body[:6 + i % 4] + [None] * (len(body) - 6 - i % 4) for body in text])
        schedule = rows if i % 3 == 0 else [rows[0], swap_pair, triangle]
        counts = []
        for x in range(3):
            # The brute reference admits every prefix-fitting row. The observed
            # bans follow from fitting these same consecutive glyphs.
            actual = fitting_rows(packet, schedule, x)
            expected = sorted(exhaustive_rows(packet, schedule, x))
            assert actual == expected, (i, x, len(actual), len(expected))
            counts.append(len(actual))
            if schedule == rows:
                assert tuple(rows[x]) in actual
        controls.append(dict(seed=18790000 + i, cards=n, counts=counts, planted_schedule=schedule == rows))
    return controls
