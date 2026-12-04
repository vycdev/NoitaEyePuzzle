"""Fit supplied calibration plus independent original-slot observations."""

import itertools
import math
import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W163"))
from common import HOLD, KNOWN, SIZE, slots


DOSES = (("base", None, 0), ("chron2", "chron", 2), ("chron4", "chron", 4),
         ("uniform2", "uniform", 2), ("uniform4", "uniform", 4))


def stream(label):
    return random.Random(f"W205:{label}")


def trace(tokens, schedule):
    a, b, depth = schedule
    tape = list(range(SIZE))
    result = []
    for token in tokens:
        rank = (a * token + b) % SIZE
        result.append(tape[rank])
        slots.move(tape, rank, depth)
    return result


def extend(bound, pairs):
    """Return the exact deck-permutation constraints, or a contradiction."""
    forward = dict(bound)
    inverse = {glyph: slot for slot, glyph in bound.items()}
    for slot, glyph in pairs:
        if forward.get(slot, glyph) != glyph or inverse.get(glyph, slot) != slot:
            return None
        forward[slot], inverse[glyph] = glyph, slot
    return forward


def close(bound):
    if len(bound) == SIZE - 1:
        slot = (set(range(SIZE)) - bound.keys()).pop()
        glyph = (set(range(SIZE)) - set(bound.values())).pop()
        return {**bound, slot: glyph}
    return bound


def frontier(cribs, wire, menu, budget):
    fits = {}
    for index, schedule in enumerate(menu):
        if index % 64 == 0:
            budget.check()
        failed, linked = slots.scan(cribs, wire, schedule, SIZE, 30)
        if failed is None:
            fits[index] = {slot: glyph for slot, glyph, _ in linked}
    return fits


def forced(fits):
    maps = iter(fits.values())
    fixed = close(next(maps)).copy()
    for bound in maps:
        other = close(bound)
        fixed = {slot: glyph for slot, glyph in fixed.items() if other.get(slot) == glyph}
    return fixed


def select(fits, calibration, planted, deck, label):
    fixed = forced(fits)
    reachable = {}
    for body, tokens in enumerate(calibration):
        for cell, slot in enumerate(trace(tokens[:48], planted)[KNOWN:], KNOWN):
            if slot not in fixed:
                reachable.setdefault(slot, (body, cell))
    ordered = list(reachable)[:4]
    other = sorted(set(range(SIZE)) - fixed.keys() - set(ordered))
    uniform = stream(label).sample(other, min(4, len(other)))
    assert all(deck[slot] == glyph for slot, glyph in fixed.items())
    return {
        "fixed": sorted(fixed.items()),
        "reachable": [[slot, deck[slot], *coordinate] for slot, coordinate in reachable.items()],
        "other": other,
        "chron": [[slot, deck[slot]] for slot in ordered],
        "uniform": [[slot, deck[slot]] for slot in uniform],
    }


def doses(selection):
    for name, kind, n in DOSES:
        selected = selection[kind][:n] if kind else []
        yield name, selected if len(selected) == n else None


def consensus(rows):
    options = [set() for _ in range(HOLD)]
    for row in rows:
        for choices, value in zip(options, row):
            choices.add(value)
    return [next(iter(choices)) if len(choices) == 1 else None for choices in options]


def constraints(candidates, target, fits, menu):
    horizon = len(target)
    for index, base in fits.items():
        for name, candidate in enumerate(candidates):
            card_ids = trace(candidate[:horizon + HOLD], menu[index])
            bound = extend(base, zip(card_ids[:horizon], target))
            if bound is not None:
                yield index, name, bound, card_ids[horizon:]


def solve_window(candidates, targets, fits, menu, selection, budget):
    results = {}
    for horizon, target in targets:
        rows = list(constraints(candidates, target, fits, menu))
        arm_rows = {}
        for arm, anchors in doses(selection):
            budget.check()
            if anchors is None:
                arm_rows[arm] = None
                continue
            supports = [(index, name, close(joined), following)
                        for index, name, base, following in rows
                        for joined in [extend(base, anchors)] if joined is not None]
            forecasts = [[bound.get(slot) for slot in following]
                         for _, _, bound, following in supports]
            arm_rows[arm] = {
                "schedules": [[index for index, entry, _, _ in supports if entry == name]
                              for name in range(len(candidates))],
                "candidate_consensus": [consensus(row for row, (_, entry, _, _) in zip(forecasts, supports)
                                                  if entry == name) for name in range(len(candidates))],
                "joint_consensus": consensus(forecasts),
            }
        results[str(horizon)] = arm_rows
    return results


def rejection_slots(bound, deck):
    """Either endpoint of a moved binding contradicts the supplied true deck."""
    inverse = {glyph: slot for slot, glyph in enumerate(deck)}
    return {slot for source, glyph in bound.items() if deck[source] != glyph
            for slot in (source, inverse[glyph])}


def minimal_masks(masks):
    kept = []
    for mask in sorted({frozenset(mask) for mask in masks}, key=lambda x: (len(x), sorted(x))):
        if not any(other <= mask for other in kept):
            kept.append(mask)
    return kept


def hit_counts(masks, pool, limit=4):
    """Exact counts of unordered d-subsets hitting every witness mask."""
    pool = set(pool)
    masks = minimal_masks(mask & pool for mask in masks)
    if any(not mask for mask in masks):
        return [0] * (limit + 1)
    if not masks:
        return [math.comb(len(pool), d) for d in range(limit + 1)]
    full = (1 << len(masks)) - 1
    counts = [{0: 1}, *({} for _ in range(limit))]
    for slot in sorted(pool):
        bitmask = sum(1 << i for i, mask in enumerate(masks) if slot in mask)
        for d in range(limit, 0, -1):
            for before, n in counts[d - 1].items():
                after = before | bitmask
                counts[d][after] = counts[d].get(after, 0) + n
    return [row.get(full, 0) for row in counts]


def brute_hits(masks, pool, dose):
    return sum(all(set(draw) & mask for mask in masks)
               for draw in itertools.combinations(pool, dose))
