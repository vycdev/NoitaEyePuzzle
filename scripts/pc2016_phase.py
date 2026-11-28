"""Glyph-equality counts and exact Separator phase clauses for the Noita puzzle."""

from collections import Counter
from dataclasses import dataclass
from itertools import chain, combinations, pairwise
from math import log2
from statistics import mean

import numpy as np

from os1967_filter import Census


@dataclass(frozen=True, order=True)
class Pair:
    early: tuple[int, int]
    late: tuple[int, int]


@dataclass(frozen=True)
class Certificate:
    pair: Pair
    glyph: int

    def supported(self, schedules, displacements=None, *, cancel_common=True):
        """Use space bits alone, or restrict them to moves of this glyph."""
        (i, a), (j, b) = self.pair.early, self.pair.late
        left, right = (schedules[i], schedules[j]) if displacements is None else (
            displacements[i].get(self.glyph, 0), displacements[j].get(self.glyph, 0))
        before_a, before_b = (1 << a) - 1, (1 << b) - 1
        between = before_a ^ before_b
        if i == j:
            return bool(left & between)
        if not cancel_common:
            return bool((left & before_a) or (right & before_b))
        differing_space = schedules[i] ^ schedules[j]
        return bool(((left | right) & differing_space & before_a) or (right & between))

    def record(self):
        (i, a), (j, b) = self.pair.early, self.pair.late
        return dict(glyph=self.glyph, early=[i, a], late=[j, b],
                    differing_space=[i, j, 0, a] if i != j and a else None,
                    later_space=[j, a, b])


def pairs(lengths, opening, cards):
    duplicate = {(j, t) for _, j, depth in opening for t in range(depth)}
    columns = [tuple((i, t) for i, length in enumerate(lengths)
                     if t < length and (i, t) not in duplicate)
               for t in range(max(lengths))]
    return [
        Pair(left, right)
        for a, early in enumerate(columns)
        for b in range(a + 1, len(columns))
        if (b - a) % cards in (1, cards - 1)
        for left in early
        for right in columns[b]
    ]


def certificates(bodies, candidates):
    return [Certificate(pair, bodies[i][a])
            for pair in candidates for (i, a), (j, b) in [(pair.early, pair.late)]
            if bodies[i][a] == bodies[j][b]]


def space_bits(source, space):
    return [sum(1 << t for t, letter in enumerate(row) if letter == space) for row in source]


def trace(bodies, key, space):
    """Replay in glyph-to-site coordinates and record physically displaced cards."""
    cards = len(key["deck"])
    initial = [key["deck"].index(g) for g in range(cards)]
    pushes = [[row.index(site) for site in range(cards)] for row in key["moves"]]
    readers = {p: letter for letter, p in enumerate(key["sites"])}
    source, displacements, phases = [], [], []
    for body in bodies:
        positions = initial.copy()
        text, moved, observed_phases = [], {}, []
        for t, glyph in enumerate(body):
            site = positions[glyph]
            letter = readers[site]
            observed_phases.append((site + t) % cards)
            text.append(letter)
            advanced = [(p - 1) % cards for p in positions]
            positions = [pushes[letter][p] for p in advanced]
            if letter == space:
                for g, (before, after) in enumerate(zip(advanced, positions, strict=True)):
                    if before != after:
                        moved[g] = moved.get(g, 0) | (1 << t)
        source.append(text)
        displacements.append(moved)
        phases.append(observed_phases)
    return source, displacements, phases


def verify_physical(clauses, source, displacements, phases, space):
    schedule = space_bits(source, space)
    stats = Counter({key: 0 for key in
                     ("within", "cross", "wrapped", "false_reset", "false_cancelled", "phase_equal")})
    for clause in clauses:
        (i, a), (j, b) = clause.pair.early, clause.pair.late
        stats["within" if i == j else "cross"] += 1
        stats["wrapped"] += b - a != 1
        stats["false_reset"] += not clause.supported(schedule, displacements, cancel_common=False)
        stats["false_cancelled"] += not clause.supported(schedule, displacements)
        stats["phase_equal"] += phases[i][a] == phases[j][b]
    return dict(stats)


def protected_cells(layout):
    keep = [set() for _ in layout["lengths"]]
    for i, j, depth in layout["opening_pairs"]:
        for b in (i, j):
            keep[b].update(range(depth + 1))
    for i, a, j, b, width in layout["windows"]:
        keep[i].update(range(a, a + width))
        keep[j].update(range(b, b + width))
    return keep


def shuffle(bodies, keep, rng, tick):
    """Draw independently conditional on each body histogram and zero doubles."""
    shuffled = []
    for body, fixed in zip(bodies, keep, strict=True):
        cells = [t for t in range(len(body)) if t not in fixed]
        pool = [body[t] for t in cells]
        result = body.copy()
        for _ in range(20000):
            tick()
            rng.shuffle(pool)
            for t, glyph in zip(cells, pool, strict=True):
                result[t] = glyph
            if all(a != b for a, b in pairwise(result)):
                break
        else:
            raise RuntimeError("No zero-double shuffle within the frozen rejection limit")
        shuffled.append(result)
    return shuffled


class Deficit:
    def __init__(self, lengths, candidates, keep, early, draws):
        offsets = [sum(lengths[:i]) for i in range(len(lengths))]
        cross = [pair for pair in candidates if pair.early[0] != pair.late[0]]
        self.left = np.array([offsets[i] + t for i, t in (p.early for p in cross)], dtype=np.intp)
        self.right = np.array([offsets[i] + t for i, t in (p.late for p in cross)], dtype=np.intp)
        self.early = np.array([p.late[1] < early for p in cross], dtype=bool)
        self.keep, self.draws = keep, draws
        fixed = [p.early[1] in keep[p.early[0]] and p.late[1] in keep[p.late[0]] for p in cross]
        self.exposure = {
            "early": dict(pairs=int(self.early.sum()),
                          both_fixed=sum(value for value, flag in zip(fixed, self.early, strict=True)
                                         if flag)),
            "all": dict(pairs=len(cross), both_fixed=sum(fixed)),
        }

    def count(self, bodies):
        glyphs = np.fromiter(chain.from_iterable(bodies), dtype=np.int16)
        hits = glyphs[self.left] == glyphs[self.right]
        return int(hits[self.early].sum()), int(hits.sum())

    def score(self, bodies, rng, tick):
        observed = self.count(bodies)
        null = [self.count(shuffle(bodies, self.keep, rng, tick)) for _ in range(self.draws)]
        result = {}
        for i, scope in enumerate(("early", "all")):
            histogram = Counter(row[i] for row in null)
            lower = sum(freq for value, freq in histogram.items() if value <= observed[i])
            result[scope] = dict(observed=observed[i], null_mean=mean(row[i] for row in null),
                                 lower_rank=[1 + lower, 1 + self.draws],
                                 null_histogram=dict(sorted(histogram.items())))
        return result


class PhaseCensus(Census):
    """Step 1967's census with projected phase disjunctions posted explicitly."""

    def __init__(self, glyphs, costs, tick, clauses):
        super().__init__(glyphs, costs, tick)
        self.conflicts = [[] for _ in range(self.k)]
        for clause in clauses:
            (i, a), (j, b) = clause.pair.early, clause.pair.late
            assert b == a + 1 and b < self.k
            self.conflicts[a].append((1 << i, 1 << j))

    def edges(self, state):
        _, t, mask, _ = state
        # At t the anchor group shares the space history. Only its ordinary
        # child can still have that history before the read at t + 1.
        return tuple(edge for edge in super().edges(state)
                     if not any(mask & early and (mask ^ edge[0]) & late
                                for early, late in self.conflicts[t]))


def schedule_counts(bodies, clauses, max_word, depths, tick, truth=None):
    costs = [(None if age == max_word else 0, None if age == 0 else 0)
             for age in range(max_word + 1)]
    result = {}
    for depth in depths:
        opening = [row[:depth] for row in bodies]
        local = [clause for clause in clauses if clause.pair.late[1] < depth]
        baseline = Census(opening, costs, tick)
        filtered = PhaseCensus(opening, costs, tick, local)
        before = baseline.count_at(baseline.roots, 0)
        after = filtered.count_at(filtered.roots, 0)
        assert 0 <= after <= before
        truth_ok = None
        if truth is not None:
            truth_ok = baseline.contains(truth) and filtered.contains(truth) and all(
                clause.supported(truth) for clause in local)
        bits = log2(before / after) if after else None
        result[str(depth)] = dict(before=before, after=after, phase_clauses=len(local),
                                  bits_removed=bits, truth_survives=truth_ok)
        for census in (baseline, filtered):
            for name in ("glyph_groups", "node_count", "edges", "polynomial", "multiply",
                         "coefficients", "visible_until"):
                getattr(census, name).cache_clear()
    return result
