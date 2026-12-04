"""Cross-panel coincidence counts and structure-matched phase references."""

import random
from collections import Counter
from fractions import Fraction
from itertools import combinations, product

from model import LENGTHS, NAMES, PREFIX, STEPS, non_double, rotations, stepped


TRAIN = tuple(range(6))
HOLDOUT = tuple(range(6, 9))
CELLS = tuple(tuple(range(PREFIX, size)) for size in LENGTHS)
REFERENCES = 399
MIN_TARGET_PAIRS = 4
MIN_PANEL_PAIRS = 2
AUDIT_DRAWS = (0, 198, 398)


def band(clock, width, left, right):
    same_slot = left % width == right % width
    same_rotation = clock[left] == clock[right]
    if same_rotation and not same_slot:
        return 1
    if same_slot and not same_rotation:
        return 2
    return 0


def pairs_for(indices):
    return tuple(combinations(indices, 2))


def summarize(hits, geometry):
    totals = tuple(sum(counts[b] for counts in geometry.values()) for b in (1, 2))
    count = tuple(sum(row[b] for row in hits.values()) for b in (1, 2))
    support = sum(bool(x[1]) for x in geometry.values())
    powered = totals[0] >= MIN_TARGET_PAIRS and support >= MIN_PANEL_PAIRS and totals[1] > 0
    excess = Fraction(count[0], totals[0]) - Fraction(count[1], totals[1]) if powered else None
    return {
        "target": (count[0], totals[0]),
        "nominal": (count[1], totals[1]),
        "target_panel_pairs": support,
        "excess": excess,
        "panel_pairs": {
            f"{NAMES[a]}/{NAMES[b]}": (hits[a, b][1], denominator[1], hits[a, b][2], denominator[2])
            for (a, b), denominator in geometry.items()
        },
    }


class Analysis:
    def __init__(self, cells=CELLS):
        self.cells = cells
        self.geometry = []
        width = max(LENGTHS)
        codes = []
        for steps in STEPS:
            clock = rotations(steps, width)
            table = tuple(bytes(band(clock, len(steps), t, u) for u in range(width)) for t in range(width))
            codes.append(table)
            self.geometry.append({
                pair: self.count_geometry(table, pair)
                for split in (TRAIN, HOLDOUT) for pair in pairs_for(split)
            })
        self.table = tuple(
            bytes(a + 3 * b for a, b in zip(left, right))
            for left, right in zip(*codes)
        )
        self.target_denominators = {
            split: tuple(summarize({p: [0, 0, 0] for p in pairs_for(split)}, {
                p: geometry[p] for p in pairs_for(split)
            })["excess"] is not None for geometry in self.geometry)
            for split in (TRAIN, HOLDOUT)
        }

    def count_geometry(self, table, pair):
        a, b = pair
        counts = [0, 0, 0]
        for t, u in product(self.cells[a], self.cells[b]):
            counts[table[t][u]] += 1
        return counts

    def score(self, packet, indices, detailed=False):
        panels = {}
        for i in indices:
            panel = {}
            for t in self.cells[i]:
                panel.setdefault(packet[i][t], []).append(t)
            panels[i] = panel
        tally = [{}, {}]
        for a, b in pairs_for(indices):
            left, right = panels[a], panels[b]
            bins = [0] * 9
            for label in left.keys() & right.keys():
                for t in left[label]:
                    lookup = self.table[t]
                    for u in right[label]:
                        bins[lookup[u]] += 1
            tally[0][a, b] = [sum(bins[j::3]) for j in range(3)]
            tally[1][a, b] = [sum(bins[j:j + 3]) for j in range(0, 9, 3)]
        results = tuple(summarize(hit, {p: geometry[p] for p in hit}) for hit, geometry
                        in zip(tally, self.geometry))
        return results if detailed else tuple(row["excess"] for row in results)


def independent_pairs(packet, cells, indices):
    """Direct pair loop and explicitly stepped clocks, without lookup tables."""
    results = []
    for steps in STEPS:
        phase = tuple(stepped(steps, max(LENGTHS)))
        hits, geometry = {}, {}
        for a, b in pairs_for(indices):
            hits[a, b] = [0, 0, 0]
            geometry[a, b] = [0, 0, 0]
            for t in cells[a]:
                for u in cells[b]:
                    if (u - t) % len(steps) != 0 and phase[t] == phase[u]:
                        group = 1
                    elif (u - t) % len(steps) == 0 and phase[t] != phase[u]:
                        group = 2
                    else:
                        group = 0
                    geometry[a, b][group] += 1
                    hits[a, b][group] += int(packet[a][t] == packet[b][u])
        results.append(summarize(hits, geometry))
    return tuple(results)


def rotated_options(body):
    suffix = body[PREFIX:]
    assert suffix and non_double(body)
    if suffix[0] == suffix[-1]:
        return (0,)
    return (0,) + tuple(i for i in range(1, len(suffix)) if suffix[i] != body[PREFIX - 1])


def suffix_permutation(packet, rng):
    shuffled, draws = [], []
    for body in packet:
        prefix, suffix = body[:PREFIX], body[PREFIX:]
        for attempt in range(1, 10_001):
            candidate = list(suffix)
            rng.shuffle(candidate)
            if candidate[0] != prefix[-1] and non_double(candidate):
                shuffled.append(prefix + tuple(candidate))
                draws.append(attempt)
                break
        else:
            raise RuntimeError("Suffix permutation exceeded 10,000 attempts")
    return tuple(shuffled), max(draws)


def suffix_rotation(packet, options, rng):
    rotated = []
    for body, legal in zip(packet, options):
        suffix = body[PREFIX:]
        offset = rng.choice(legal)
        rotated.append(body[:PREFIX] + suffix[offset:] + suffix[:offset])
    return tuple(rotated), 1


def audit_control(packet, original):
    for shaded, plain in zip(packet, original):
        assert shaded[:PREFIX] == plain[:PREFIX]
        assert Counter(shaded) == Counter(plain) and non_double(shaded)


def null_reference(analysis, packet, seed, sampler, audit=False):
    rng = random.Random(seed)
    options = tuple(rotated_options(body) for body in packet) if sampler == "circular" else None
    if audit and options:
        for body, legal in zip(packet, options):
            prefix, suffix = body[:PREFIX], body[PREFIX:]
            assert tuple(i for i in range(len(suffix)) if non_double(prefix[-1:] + suffix[i:] + suffix[:i])) == legal
    maxima, max_attempt = [], 0
    for trial in range(REFERENCES):
        if options:
            draw, attempts = suffix_rotation(packet, options, rng)
        else:
            draw, attempts = suffix_permutation(packet, rng)
        max_attempt = max(max_attempt, attempts)
        values = analysis.score(draw, HOLDOUT)
        maxima.append(max(x for x in values if x is not None))
        if audit and trial in AUDIT_DRAWS:
            audit_control(draw, packet)
            assert analysis.score(draw, HOLDOUT, detailed=True) == independent_pairs(draw, analysis.cells, HOLDOUT)
    return maxima, {"maximum_attempts": max_attempt, "legal_rotations": tuple(map(len, options or ()))}


def comparable(analysis, packet, references, audit=False):
    train = analysis.score(packet, TRAIN, detailed=True)
    test = analysis.score(packet, HOLDOUT, detailed=True)
    if audit:
        assert train == independent_pairs(packet, analysis.cells, TRAIN)
        assert test == independent_pairs(packet, analysis.cells, HOLDOUT)
    reports = []
    for early, late in zip(train, test):
        t, h = early["excess"], late["excess"]
        numerators = None if h is None else {
            name: 1 + sum(value >= h for value in draws) for name, draws in references.items()
        }
        passes = (t is not None and h is not None and t > 0 and h > 0 and numerators
                  and all(tail * 20 <= REFERENCES + 1 for tail in numerators.values()))
        reports.append({
            "train": numeric(early), "holdout": numeric(late),
            "tail_numerators": numerators, "flag": bool(passes),
        })
    return reports


def numeric(row):
    excess = row["excess"]
    return row | {
        "excess": float(excess) if excess is not None else None,
        "excess_exact": str(excess) if excess is not None else None,
    }
