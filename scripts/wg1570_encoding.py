"""Add length assumptions to the frozen, untied E+P puzzle formula."""

from collections import Counter
from contextlib import contextmanager

from cg1426_pool import MeteredFormula
from cs1464_engine import opening_length
from dc1483_lean import CompactPool
from kn25_1493_eager import materialize
from w4r1482_paths import add_prefix_paths

BLOCK = 32
GUARD_BASE = 650_000  # Outside the original variable range of every pinned input.


def lengths(case, width=BLOCK):
    opening = [opening_length(row) for row in case.crib]
    final = list(map(len, case.crib))
    blocks = max((end - start + width - 1) // width
                 for start, end in zip(opening, final, strict=True))
    return [[min(end, start + b * width) for start, end in zip(opening, final, strict=True)]
            for b in range(blocks + 1)]


class GuardedSink:
    def __init__(self, solver, guard_base, audit=None):
        self.solver = solver
        self.guard_base = guard_base
        self.block = 0
        self.counts = Counter()
        self.audit = audit

    @contextmanager
    def at(self, block):
        previous = self.block
        self.block = block
        try:
            yield
        finally:
            self.block = previous

    def add_clause(self, clause):
        self.counts[self.block] += 1
        if self.block:
            guard = self.guard_base + self.block
            self.send([-guard, *clause], guard)
        else:
            self.send(clause, None)

    def send(self, clause, guard):
        self.solver.add_clause(clause)
        if self.audit is not None:
            assert all(abs(lit) < self.guard_base for lit in clause[guard is not None:])
            if guard is not None:
                assert clause[0] == -guard
            self.audit.add_clause(clause[guard is not None:])


class SharedFormula(MeteredFormula):
    def bits(self, choices, width):
        # Cached permutation wires may first be requested from a later block.
        with self.solver.at(0):
            return super().bits(choices, width)


class GuardedPool(CompactPool):
    def set_blocks(self, width):
        self.emission_blocks = {}
        self.transport_blocks = {}
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            opening = opening_length(crib)
            assert all(letter is None for letter in crib[opening:])
            for i, (parent, edge) in enumerate(zip(path, path[1:])):
                block = 0 if i < opening else 1 + (i - opening) // width
                for table, item in ((self.emission_blocks, edge), (self.transport_blocks, parent)):
                    table[item] = min(block, table.get(item, block))

    def emit(self, edge):
        with self.formula.solver.at(self.emission_blocks[edge]):
            return super().emit(edge)

    def suffix_transport(self, edge, choices):
        # This transition is needed by the earliest active read of a child.
        with self.formula.solver.at(self.transport_blocks[edge]):
            return super().suffix_transport(edge, choices)

    def factor(self, move):
        # Shared canonical factors define a legal move without using any message.
        with self.formula.solver.at(0):
            return super().factor(move)


def build(solver, case, root, width=BLOCK, audit=None):
    guard_base = 25_000 if case.n == 7 else GUARD_BASE
    sink = GuardedSink(solver, guard_base, audit)
    formula = SharedFormula(sink)
    pool = GuardedPool(formula, case, root, 0)
    pool.set_blocks(width)
    materialize(pool, "E+P")
    add_prefix_paths(pool, root)
    assert formula.variables < guard_base
    blocks = len(lengths(case, width)) - 1
    assert set(sink.counts) <= set(range(blocks + 1))
    assert sum(sink.counts.values()) == formula.clauses
    return pool, [guard_base + b for b in range(1, blocks + 1)], dict(sorted(sink.counts.items()))


def activate(guards, depth):
    return guards[:depth] + [-g for g in guards[depth:]]
