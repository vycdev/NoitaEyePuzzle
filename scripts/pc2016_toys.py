"""Exhaustive small-deck checks for Noita phase certificates."""

from collections import Counter
from itertools import combinations, permutations, product

from cz1759_model import prefix_lengths
from fm1577_common import encrypt
from os1967_filter import Census
from pc2016_phase import Certificate, Pair, PhaseCensus, certificates, pairs


def physical(source, reset, readers, move):
    """Ground truth from an independently gathered physical deck."""
    cards = len(reset)
    glyphs, displaced = [], []
    for row in source:
        deck = list(reset)
        visible, events = [], []
        for letter in row:
            visible.append(deck[readers[letter]])
            deck = deck[1:] + deck[:1]
            events.append({deck[p] for p in range(cards) if move[p] != p} if letter else set())
            if letter:
                deck = [deck[p] for p in move]
        glyphs.append(visible)
        displaced.append(events)
    return glyphs, displaced


def brute_clauses(bodies, cards):
    by_glyph = {}
    for i, row in enumerate(bodies):
        for t, glyph in enumerate(row):
            if all(other[:t + 1] != row[:t + 1] for other in bodies[:i]):
                by_glyph.setdefault(glyph, []).append((i, t))
    return {
        Certificate(Pair(early, late), glyph)
        for glyph, cells in by_glyph.items()
        for early, late in combinations(sorted(cells, key=lambda cell: cell[1]), 2)
        if (late[1] - early[1]) % cards in (1, cards - 1)
    }


def witnesses(clause, source, moves):
    (i, a), (j, b) = clause.pair.early, clause.pair.late
    g = clause.glyph
    if i == j:
        within = any(g in moves[i][t] for t in range(a, b))
        return within, within
    reset = (any(g in event for event in moves[i][:a])
             or any(g in event for event in moves[j][:b]))
    cancelled = (any(g in moves[i][t] or g in moves[j][t] for t in range(a)
                     if source[i][t] != source[j][t])
                 or any(g in moves[j][t] for t in range(a, b)))
    return reset, cancelled


def schedule_check(bodies, cards, tick):
    depth = len(bodies[0])
    candidates = pairs([depth] * len(bodies), prefix_lengths(bodies), cards)
    clauses = certificates(bodies, candidates)
    zero_costs = [(0, None), (0, 0), (None, 0)]
    base = Census(bodies, zero_costs, tick)
    added = PhaseCensus(bodies, zero_costs, tick, clauses)
    actual = 0
    relaxed = 0
    for flags in product(range(1 << depth), repeat=len(bodies)):
        before = base.contains(flags)
        after = added.contains(flags)
        assert after == (before and all(c.supported(flags) for c in clauses))
        actual += after
        relaxed += before
    assert actual == added.count_at(added.roots, 0)
    assert relaxed == base.count_at(base.roots, 0)
    return actual, relaxed


def toy_checks(tick):
    cards = 5
    source = ([0, 1, 0, 0, 1, 0, 1, 0], [0, 0, 1, 0, 1, 0, 0, 1])
    opening = prefix_lengths(source)
    candidates = pairs(list(map(len, source)), opening, cards)
    schedules = [sum(1 << t for t, letter in enumerate(row) if letter)
                 for row in source]
    identity = list(range(cards))
    results = {mode: Counter() for mode in ("separated", "adjacent")}
    examples = set()
    for reset in permutations(range(cards)):
        tick()
        for readers in permutations(range(cards), 2):
            mode = "adjacent" if (readers[0] - readers[1]) % cards in (1, cards - 1) else "separated"
            stats = results[mode]
            for x, y in combinations(range(cards), 2):
                move = identity.copy()
                move[x], move[y] = y, x
                bodies, displaced = physical(source, reset, readers, move)
                assert bodies == encrypt(source, list(reset), [identity, move], readers)
                actual = set(certificates(bodies, candidates))
                assert actual == brute_clauses(bodies, cards)
                moves = [{g: sum(1 << t for t, event in enumerate(row) if g in event)
                          for g in range(cards)} for row in displaced]
                stats["keys"] += 1
                for clause in actual:
                    basic, stronger = witnesses(clause, source, displaced)
                    assert basic == clause.supported(schedules, moves, cancel_common=False)
                    assert stronger == clause.supported(schedules, moves)
                    assert not stronger or basic
                    stats["clauses"] += 1
                    stats["false_reset"] += not basic
                    stats["false_cancelled"] += not stronger
                    stats["wrap_clauses"] += clause.pair.late[1] - clause.pair.early[1] != 1
                if reset == tuple(identity):
                    examples.add(tuple(tuple(row[:4]) for row in bodies))
    assert results["separated"]["clauses"] and results["separated"]["wrap_clauses"]
    assert results["separated"]["false_cancelled"] == results["separated"]["false_reset"] == 0
    assert results["adjacent"]["false_cancelled"] > 0
    total = [schedule_check(rows, cards, tick) for rows in sorted(examples)]
    assert sum(a for a, _ in total) > 0
    return {mode: dict(row) for mode, row in results.items()} | {
        "opening_examples": len(examples), "schedule_assignments": len(examples) * 256,
        "opening_survivors": sum(a for a, _ in total), "step1967_survivors": sum(b for _, b in total)}
