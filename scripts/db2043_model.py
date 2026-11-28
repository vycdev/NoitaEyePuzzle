"""Density-constrained schedule sampling and the step 2033 score adapter."""

import ctypes as ct
from functools import cache
from itertools import accumulate, chain, pairwise
from math import prod

from sl2033_model import BYTES, INTS, Scorer, set_bits


class BandSchedule:
    """One exact count for all grammar-legal schedules inside the body bands."""

    def __init__(self, layout, bands):
        self.layout, self.bands = layout, bands
        self.masks = tuple(sum(layout.at[j] for j in path) for path in layout.paths)
        members = [[] for _ in layout.at]
        ends = [[] for _ in layout.at]
        for b, path in enumerate(layout.paths):
            for j in path:
                members[j].append(b)
            ends[path[-1]].append(b)
        self.members = tuple(tuple(row) for row in members)
        ceilings = [min(bands[b][1] for b in bodies) for bodies in members]
        self.edges = tuple(tuple(set_bits(m)) for m in layout.adjacent)
        self.shifts = tuple(sorted({tuple(sorted((path[i], path[i + gap])))
                                    for path in layout.paths for gap in range(2, 9)
                                    for i in range(len(path) - gap)}))

        @cache
        def count(j, age, spaces):
            return sum(weight for _, _, weight in self.options(j, age, spaces))

        def options(j, age, spaces):
            for value, next_age in layout.transitions(age):
                new = spaces + value
                if new > ceilings[j] or any(new < bands[b][0] for b in ends[j]):
                    continue
                weight = prod(count(k, next_age, new) for k in layout.children[j])
                if weight:
                    yield value, next_age, weight

        self.options = options
        self.count = count
        self.total = prod(count(j, -1, 0) for j in layout.roots)
        if not self.total:
            raise ValueError("empty space-band schedule space")

    def spaces(self, bits):
        return tuple((bits & mask).bit_count() for mask in self.masks)

    def violations(self, bits):
        return tuple(b for b, (count, (lo, hi)) in
                     enumerate(zip(self.spaces(bits), self.bands, strict=True)) if not lo <= count <= hi)

    def uniform(self, rng):
        bits = 0
        pending = [(j, -1, 0) for j in self.layout.roots]
        while pending:
            j, age, spaces = pending.pop()
            draw = rng.randrange(self.count(j, age, spaces))
            for flag, next_age, weight in self.options(j, age, spaces):
                if draw < weight:
                    bits |= self.layout.at[j] * flag
                    pending.extend((k, next_age, spaces + flag) for k in self.layout.children[j])
                    break
                draw -= weight
        return bits

    def proposal(self, bits, rng):
        kind = rng.randrange(3)
        if kind == 0:
            edits = rng.choice(self.shifts) if self.shifts else rng.choice(self.edges)
        elif kind == 1:
            edits = rng.choice(self.edges)
        else:
            edits = tuple(rng.sample(range(self.layout.size), 2))
        if kind != 2 and bool(bits & self.layout.at[edits[0]]) == bool(bits & self.layout.at[edits[1]]):
            return None
        trial = self.layout.edit(bits, edits)
        if trial is None:
            return None
        affected = set(self.members[edits[0]]) | set(self.members[edits[1]])
        for b in affected:
            lo, hi = self.bands[b]
            if not lo <= (trial & self.masks[b]).bit_count() <= hi:
                return None
        return edits, trial


def grade_library(path):
    dll = ct.CDLL(str(path))
    dll.db_bank_grade.argtypes = [ct.c_int] * 3 + [INTS] * 3 + [BYTES, ct.c_int]
    dll.db_bank_grade.restype = ct.c_int
    return dll


def c_ints(values):
    values = tuple(values)
    return (ct.c_int * len(values))(*values)


class GradedScore(Scorer):
    def __init__(self, legacy, grade, layout, move, readers, deadline):
        super().__init__(legacy, layout, move, readers, deadline)
        self.bank_grade = grade.db_bank_grade
        self.offsets = c_ints([0, *accumulate(map(len, layout.rows))])
        self.glyphs = c_ints(chain.from_iterable(layout.rows))
        self.move_vector = c_ints(move)
        self.decisions = c_ints(chain.from_iterable(layout.paths))
        self.grade_calls = 0
        self.max_grade = 0
        self.components = None

    def grade(self, bits, exact_tiny=True):
        space = (ct.c_uint8 * len(self.decisions))(*(bits >> j & 1 for j in self.decisions))
        result = self.bank_grade(self.cards, self.readers, len(self.layout.rows), self.offsets,
                                 self.glyphs, self.move_vector, space, exact_tiny)
        if result < 0:
            raise ValueError("bank grade requires at least one anchor-consistent site")
        return result

    def _run(self, bits, n):
        legacy = super()._run(bits, n)
        extra = 0
        if legacy == 1:
            extra = self.grade(self.bits)
            if self.cards > 7:
                extra = max(1, extra)
            if extra <= 0:
                raise ValueError("legacy bank failure had zero exact grade")
            self.grade_calls += 1
            self.max_grade = max(self.max_grade, extra)
        self.components = [legacy, extra, legacy + extra]
        self.value = legacy + extra
        return self.value

    def stats(self):
        return dict(super().stats(), graded_failures=self.grade_calls, max_G=self.max_grade)
