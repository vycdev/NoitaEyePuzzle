"""Add exact deck-copy clauses when a practice-key model fails replay."""
from cg1426_pool import MeteredFormula
from fm1577_encoding import MovePool, opening_root
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import Deck

DEFER_KNOWN = 4
BATCH = 4
ROUND_LIMIT = 128


class LazyMovePool(MovePool):
    def __init__(self, solver, case, law):
        self.pending = {}
        self.eager_edges = set()
        self.deck_edges = {}
        self.port_rows = None
        self.rounds = []
        self.eager_counts = 0
        # Each transition is named by the glyph prefix after taking that step.
        for crib, cipher in zip(case.crib, case.ciphertext, strict=True):
            known = crib.index(None) if None in crib else len(crib)
            self.eager_edges.update(tuple(cipher[:step])
                                    for step in range(1, known - DEFER_KNOWN))
        super().__init__(MeteredFormula(solver), case, opening_root(case, law), law)
        self.register_bits()

    def register_bits(self):
        # A wholly deferred deck may contain unmentioned bits. Reserve the SAT
        # index range so a candidate projection can inspect every deck.
        if self.formula.solver.nof_vars() < self.formula.variables:
            top = self.formula.variables
            self.formula.add(top, -top)

    def move_deck(self, source, destination, move):
        if not self.deck_edges:
            self.deck_edges = {id(deck): edge for edge, deck in self.decks.items()}
        edge = self.deck_edges[id(destination)]
        if edge in self.eager_edges:
            self.eager_counts += 1
            super().move_deck(source, destination, move)
        else:
            self.pending[edge] = (source, destination, move, None)

    def suffix_transport(self, edge, choices):
        if len(choices) == 1:
            x = next(iter(choices))
            route = self.constant_route[x]
            if route is not None:
                self.decks[edge] = self.decks[edge[:-1]].permuted(route)
                self.topology["collapsed_suffix_links"] += 1
                return
        with self.formula.section("deferred_deck_bits"):
            self.decks[edge] = Deck(self.formula, self.n)
        self.pending[edge] = (self.decks[edge[:-1]], self.decks[edge], None, choices)
        self.topology["suffix_links"] += 1

    def make_port_rows(self):
        """Factor a W4 matrix into four ordered displaced arcs, padded by n."""
        f, n = self.formula, self.n
        width = min(4, n)
        bits = n.bit_length()
        rows = []
        for move in self.moves:
            targets = [{j: f.fresh() for j in range(n + 1)} for _ in range(width)]
            for port in targets:
                f.exactly_one(list(port.values()))
            for j in range(n):
                diag = move.inverse[j].get((j + 1) % n, FALSE)
                f.exactly_one([diag, *(port[j] for port in targets)])
            for left, right in zip(targets, targets[1:]):
                for j, here in left.items():
                    for k in range(min(j + 1, n)):
                        f.add(-here, -right[k])
            ports = []
            for target in targets:
                sources = [f.fresh() for _ in range(bits)]
                for j, guard in target.items():
                    old = move.bits(True, j) if j < n else None
                    if old is None:
                        for offset, bit in enumerate(sources):
                            f.add(-guard, bit if n >> offset & 1 else -bit)
                    else:
                        for offset, bit in enumerate(sources):
                            f.equality(guard, bit, old[offset] if offset < len(old) else FALSE)
                ports.append((f.bits(target, bits), sources))
            rows.append(ports)
        return rows

    def select_port(self, choices, port, end):
        f = self.formula
        columns = zip(*(self.port_rows[x][port][end] for x in choices), strict=True)
        selected = []
        for column in columns:
            if len(set(column)) == 1:
                selected.append(column[0])
            else:
                bit = f.fresh()
                for guard, value in zip(choices.values(), column, strict=True):
                    f.equality(guard, bit, value)
                selected.append(bit)
        positions = [j for j in range(self.n + 1)
                     if all(abs(bit) != 1 or (bit == TRUE) == bool(j >> offset & 1)
                            for offset, bit in enumerate(selected))]
        return dict(self.route_guards(selected, positions, TRUE, len(selected) - 1))

    def copy_sparse_suffix(self, source, target, choices):
        f, n = self.formula, self.n
        if self.port_rows is None:
            with f.section("w4_displaced_arc_channels"):
                self.port_rows = self.make_port_rows()
        guards = []
        for port in range(min(4, n)):
            target_ports = self.select_port(choices, port, 0)
            old_ports = self.select_port(choices, port, 1)
            guards.append(target_ports)
            carried = [f.fresh() for _ in range(self.label_width)]
            for j in range(n):
                for bit, source_bit in zip(carried, source.bits(j), strict=True):
                    f.equality(old_ports.get(j, FALSE), bit, source_bit)
                for bit, target_bit in zip(carried, target.bits(j), strict=True):
                    f.equality(target_ports.get(j, FALSE), bit, target_bit)
        for j in range(n):
            changed = [port.get(j, FALSE) for port in guards]
            for left, right in zip(source.bits((j + 1) % n), target.bits(j), strict=True):
                if left != right:
                    f.add(*changed, -left, right)
                    f.add(*changed, left, -right)

    def copy_edge(self, edge):
        source, target, move, choices = self.pending.pop(edge)
        with self.formula.section("refined_transport"):
            if move is not None or len(choices) == 1:
                super().move_deck(source, target, move or self.moves[next(iter(choices))])
            elif self.law == "W4":
                self.copy_sparse_suffix(source, target, choices)
            else:
                for j in range(self.n):
                    for old, guard in self.thin_route(choices, j).items():
                        for left, right in zip(source.bits(old), target.bits(j), strict=True):
                            self.formula.equality(guard, left, right)

    def check(self, values):
        """Compare each deck to the true physical walk, stopping at its first error."""
        key, _ = self.candidate(values)
        routes = [[(old + 1) % self.n for old in row] for row in key["T"]]
        selected = {}
        errors = []
        text = []
        for message, path in enumerate(self.paths):
            deck = key["q"]
            body = []
            for index, edge in enumerate(path[1:]):
                state = self.decks[path[index]]
                matches = all((bit in values) == bool(glyph >> offset & 1)
                              for j, glyph in enumerate(deck)
                              for offset, bit in enumerate(state.bits(j)))
                if not matches:
                    first = path[index]
                    assert first in self.pending, (message, index)
                    errors.append((message, index))
                    for following in path[index:index + BATCH]:
                        if following in self.pending:
                            selected[following] = None
                    break
                letter = next(x for x, lit in self.letters[edge].items() if lit in values)
                assert deck[self.readers[letter]] == edge[-1]
                body.append(letter)
                deck = [deck[old] for old in routes[letter]]
            text.append(body)
        if not errors:
            return key | {"plaintext": text}
        before = self.formula.clauses
        for edge in selected:
            self.copy_edge(edge)
        self.register_bits()
        assert self.formula.clauses > before
        self.rounds.append(dict(first_mismatches=errors, copies=len(selected),
                                clauses=self.formula.clauses - before))
        return None
