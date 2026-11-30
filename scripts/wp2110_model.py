"""Redundant propagation for known crib paths in the Separator puzzle."""

from collections import defaultdict
from itertools import combinations

from cp2106_model import Transport


class CribTransport(Transport):
    def __init__(self, case, formula, deadline):
        self.inverse_bits = None
        super().__init__(case, formula, deadline)
        if not self.clash:
            self.all_different()
            self.crib_relations()

    def position(self, glyph, history):
        key = glyph, history
        if history == 0 or key in self.positions:
            return super().position(glyph, history)
        result = super().position(glyph, history)
        older, clock, gate = self.histories[history]
        if gate == self.f.true:
            self.add_reverse_channel(glyph, older, clock, result)
        return result

    def add_reverse_channel(self, glyph, older, clock, image):
        # At a proved space, the source of every output slot is the inverse
        # key image. Encode the reverse direction in addition to the forward
        # channel. Fixed slots already have direct equality clauses.
        if self.inverse_bits is None:
            self.inverse_bits = [self.binary(column) for column in zip(*self.forward, strict=True)]
        delta = clock - self.histories[older][1]
        previous = self.position(glyph, older)
        source = self.binary([previous[(p + delta) % self.n] for p in range(self.n)])
        for p, hit in enumerate(image):
            for left, right in zip(source, self.inverse_bits[p], strict=True):
                self.f.add([-hit, self.fixed[p], -left, right])
                self.f.add([-hit, self.fixed[p], left, -right])

    def all_different(self):
        # Every fixed history describes a permutation of the reset deck, so
        # distinct tracked cards cannot land in the same slot.
        groups = defaultdict(list)
        for (_, history), row in self.positions.items():
            groups[history].append(row)
        for rows in groups.values():
            if len(rows) > 1:
                for column in zip(*rows, strict=True):
                    self.f.count(list(column), 1)
            self.check()

    def crib_relations(self):
        # Both reads start from a common deck immediately after their LCA.
        # If the clean coordinate avoids the move support on both branches,
        # the observations must agree exactly as they would under rotation.
        moves = {}
        for i in self.labels:
            parent = self.nodes[i][0]
            events = moves[parent] if parent >= 0 else ()
            if parent >= 0 and self.labels[parent] == self.space:
                events = (*events, parent)
            moves[i] = events
        for i, j in combinations(self.labels, 2):
            if self.nodes[i][1] != self.nodes[j][1] and self.labels[i] != self.labels[j]:
                continue
            first, second = moves[i], moves[j]
            if first == second:
                continue
            events = sorted(set(first).symmetric_difference(second))
            self.relation(i, j, events)
            self.check()
