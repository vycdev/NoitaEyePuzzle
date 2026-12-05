"""Repeated-glyph transport for the shared-width Separator opening solver."""
from collections import defaultdict

import mp2130_formula as old


class FactoredJoin(old.SharedJoin):
    def extend(self, horizon):
        # SharedJoin receives just the clipped, fully supplied opening once.
        assert self.active == 0 == len(self.transitions)
        assert horizon == max(map(len, self.paths))
        assert len(self.labels) == len(self.cells)
        f = self.f
        for i, (parent, glyph) in enumerate(self.cells):
            deck = self.decks[parent]
            token = self.labels[i]
            hits = self.hits[i] = self.site[token]
            for slot, hit in hits.items():
                self.require_glyph(hit, deck[slot], glyph)
            if i in self.internal:
                base = deck[1:] + deck[:1]
                if token == self.space:
                    trigger = hits[self.space_site]
                    out = self.add_advance(base, trigger)
                    self.transitions.append((i, trigger, base, out))
                    self.decks[i] = out
                else:
                    self.decks[i] = base
        for board, cards in self.fixed_boards.items():
            if board in self.decks:
                for slot, glyph in cards.items():
                    for digit, bit in enumerate(self.decks[board][slot]):
                        f.add([bit if glyph >> digit & 1 else -bit])
        self.active = horizon

    def add_board_joins(self):
        observations = defaultdict(dict)
        for board, reads in self.crib_boards.items():
            for token, shift, glyph in reads:
                observations[glyph].setdefault(board, (token, shift))
        start_vars, start_clauses = self.f.variables, self.f.clauses
        statistics = dict(repeated_glyphs=0, singleton_glyphs=0, factored_edges=0,
                          latent_positions=0, direct_edges=0)
        for boards in observations.values():
            if len(boards) < 2:
                statistics['singleton_glyphs'] += 1
                continue  # The physical deck and completion still enforce injectivity.
            statistics['repeated_glyphs'] += 1
            paths = [self.path_to_root(board) for board in boards]
            common = set.intersection(*(set(path) for path in paths))
            edges = set()
            for path in paths:
                for child in path:
                    if child in common:
                        break
                    edges.add(child)
            positions = {}
            for child in sorted(edges):
                parent, shift = self.edges[child]
                for node in (parent, child):
                    if node in positions:
                        continue
                    if node in boards:
                        token, step = boards[node]
                        row = {(p + step) % self.n: flag for p, flag in self.site[token].items()}
                    else:
                        row = {p: self.f.new() for p in range(self.n)}
                        self.f.exactly_one(list(row.values()))
                        statistics['latent_positions'] += 1
                    positions[node] = row
                statistics['direct_edges'] += int(parent in boards and child in boards)
                self.transport(positions[parent], positions[child], shift)
            statistics['factored_edges'] += len(edges)
        self.factored = dict(statistics, transport_variables=self.f.variables - start_vars,
                             transport_clauses=self.f.clauses - start_clauses)

    def path_to_root(self, node):
        path = [node]
        while node in self.edges:
            node = self.edges[node][0]
            path.append(node)
        return path

    def transport(self, before, after, shift):
        # Conditional membership of this glyph on a selected permutation arc.
        # Domain exclusions remain guarded by SharedJoin's width selectors.
        for dest, sources in enumerate(self.moves):
            right = after.get(dest)
            for source, arc in sources.items():
                left = before.get((source + shift) % self.n)
                if left == right:
                    continue
                guard = [] if arc is None else [-arc]
                if left is not None:
                    self.f.add([*guard, -left] if right is None else [*guard, -left, right])
                if right is not None:
                    self.f.add([*guard, -right] if left is None else [*guard, -right, left])


class FactoredFormula(old.SelectorFormula):
    def __init__(self, case, widths):
        from unittest.mock import patch

        with patch.object(old, 'SharedJoin', FactoredJoin):
            super().__init__(case, widths)

    def shape(self):
        return super().shape() | (self.model.factored if self.model else {})
