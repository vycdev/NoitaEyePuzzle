"""Independent literal remove-and-insert replay and complete toy keys."""

import itertools
import math
import random

import slots


def menu(size, n, representatives=True):
    """Use union-of-endpoints span condition, independently of historical eligible."""
    end = (size + 1) // 2 if representatives else size
    result = []
    for a in range(1, end):
        for b in range(size):
            reads = {(a * p + b) % size for p in range(n)}
            for k in set(range(size)) - reads:
                if {0, size - 1} <= reads | {k}:
                    result.append((a, b, k))
    return sorted(result)


def trace(text, deck, schedule):
    a, b, depth = schedule
    deck = list(deck)
    outputs = []
    for p in text:
        rank = (a * p + b) % len(deck)
        card = deck.pop(rank)
        outputs.append(card)
        deck.insert(depth, card)
    return outputs, deck


def scan(cribs, cipher, schedule, size):
    """Rebuild the slot pattern with literal actions, then compare it to glyphs."""
    seen_slot, seen_glyph = {}, {}
    a, b, depth = schedule
    here = 0
    for crib, row in zip(cribs, cipher):
        deck = list(range(size))
        for p, glyph in zip(crib, row):
            slot = deck.pop((a * p + b) % size)
            if slot in seen_slot and seen_slot[slot][0] != glyph:
                return (seen_slot[slot][1], here, "slot"), None
            if glyph in seen_glyph and seen_glyph[glyph][0] != slot:
                return (seen_glyph[glyph][1], here, "glyph"), None
            deck.insert(depth, slot)
            seen_slot.setdefault(slot, (glyph, here))
            seen_glyph.setdefault(glyph, (slot, here))
            here += 1
    bindings = [(slot, glyph, cell) for slot, (glyph, cell) in seen_slot.items()]
    # Independent physical replay with only the witnessed cards named.
    deck = [None] * size
    for slot, glyph, _ in bindings:
        deck[slot] = glyph
    for crib, row in zip(cribs, cipher):
        assert trace(crib, deck, schedule)[0] == row
    return None, bindings


def project(cribs, following, schedule, bindings, size, alphabet_size):
    a, b, depth = schedule
    inv = pow(a, -1, size)
    initial = [None] * size
    for slot, glyph, _ in bindings:
        initial[slot] = glyph
    results = []
    for crib, wire in zip(cribs, following):
        _, deck = trace(crib, initial, schedule)
        row = []
        for glyph in wire:
            if glyph not in deck:
                break
            rank = deck.index(glyph)
            letter = ((rank - b) * inv) % size
            if letter >= alphabet_size:
                break
            row.append(letter)
            deck.insert(depth, deck.pop(rank))
        results.append(row + [None] * (len(wire) - len(row)))
    return results


def decode_toy(crib, wire, schedule, deck, n):
    a, b, depth = schedule
    inv = pow(a, -1, len(deck))
    _, state = trace(crib, deck, schedule)
    answer = []
    for glyph in wire:
        rank = state.index(glyph)
        p = ((rank - b) * inv) % len(deck)
        if p >= n:
            break
        answer.append(p)
        state.insert(depth, state.pop(rank))
    return answer


def check_toys():
    size, n, width = 5, 3, 4
    schedules = menu(size, n)
    decks = list(itertools.permutations(range(size)))
    counts = dict(cases=0, full_keys=0, accepted_keys=0, projected_key_cells=0, slot=0, glyph=0)
    for seed in range(122000, 122024):
        rng = random.Random(seed)
        schedule, deck = rng.choice(schedules), rng.choice(decks)
        root = [rng.randrange(n) for _ in range(2)]
        bodies = [root + [p] + [rng.randrange(n) for _ in range(5)] for p in range(n)]
        cipher = [trace(body, deck, schedule)[0] for body in bodies]
        cribs = [row[:width] for row in bodies]
        alternate = [row.copy() for row in cribs]
        alternate[0][-1] = (alternate[0][-1] + 1) % n
        control = [row.copy() for row in cribs]
        control[1][0], control[1][1] = (control[1][0] + 1) % n, (control[1][1] + 1) % n
        wire = [row[:width] for row in cipher]
        following = [row[width:] for row in cipher]
        for arm in (cribs, alternate, control):
            for candidate in schedules:
                found = slots.scan(arm, wire, candidate, size, n)
                assert found == scan(arm, wire, candidate, size)
                conflict, bindings = found
                witnesses = [
                    key for key in decks if all(
                        trace(row, key, candidate)[0] == observed for row, observed in zip(arm, wire)
                    )
                ]
                counts["cases"] += 1
                counts["full_keys"] += len(decks)
                counts["accepted_keys"] += len(witnesses)
                if conflict:
                    assert not witnesses
                    counts[conflict[2]] += 1
                    continue
                assert len(witnesses) == math.factorial(size - len(bindings))
                predictions = slots.project(arm, following, candidate, bindings, size, n)
                assert predictions == project(arm, following, candidate, bindings, size, n)
                for key in witnesses:
                    for crib, extra, prediction in zip(arm, following, predictions):
                        decoded = decode_toy(crib, extra, candidate, key, n)
                        for i, p in enumerate(prediction):
                            if p is not None:
                                assert i < len(decoded) and p == decoded[i]
                                counts["projected_key_cells"] += 1
    assert counts["slot"] > 0 and counts["glyph"] > 0
    return counts
