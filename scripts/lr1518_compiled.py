"""Exact window re-solve with fixed outside letters substituted before CNF."""
from cg1426_pool import MeteredFormula, ProjectedModel
from dc1483_lean import CompactPool
from kn25_1493_checks import assumptions as key_literals
from lr1518_domains import WindowDomains
from ro25b_eager import decode
from sc1409_replay_sat import FALSE, TRUE, awake, members
from sc1409_sat import Deck, FixedValues, SEED
from w4r1482_paths import add_prefix_paths


class WindowEncoding(CompactPool):
    def __init__(self, solver, case, root, text, window):
        self.domains = WindowDomains(case, root, text, window)
        super().__init__(MeteredFormula(solver), case, self.domains.root, 0)
        self.prepare("A")
        add_prefix_paths(self, self.domains.root)

    def emit(self, edge):
        if edge in self.letters:
            return self.letters[edge]
        source = self.decks[edge[:-1]]
        glyph = edge[-1]
        allowed = self.domains.options(edge, self.readers)
        with self.formula.section("emissions"):
            choices = {x: TRUE if len(allowed) == 1 else self.formula.fresh() for x in allowed}
            if len(allowed) != 1:
                self.formula.exactly_one(list(choices.values()))
            for x, lit in choices.items():
                source.observe(self.readers[x], glyph, lit)
        self.letters[edge] = choices
        return choices

    def suffix_transport(self, edge, choices):
        source = self.decks[edge[:-1]]
        masks = self.domains.masks[self.domains.nodes[edge]]
        if len(choices) == 1:
            letter = next(iter(choices))
            route = self.constant_route[letter]
            if route is not None:
                self.decks[edge] = source.permuted(route)
                self.topology["collapsed_suffix_links"] += 1
                return

        with self.formula.section("suffix_transport"):
            if not choices:
                self.decks[edge] = self.masked_deck(masks)
                return
            if len(choices) == 1:
                move = self.moves[letter]
                if sum(map(len, move.inverse)) <= 10 * self.n:
                    rows = [
                        list(source.bits(next(iter(arcs)))) if len(arcs) == 1 else None
                        for arcs in move.inverse
                    ]
                    target = self.target_deck(masks, rows)
                    self.move_deck(source, target, move)
                else:
                    target = self.masked_deck(masks)
                    self.move_deck(source, target, move)
            else:
                target = self.masked_deck(masks)
                factors = self.select_factors(choices)
                self.transfer(self.rotated(source), self.deck_bits(target), factors)
                self.topology.update(compact_swap_links=1, mux_routes=1)
        self.decks[edge] = target
        self.topology["suffix_links"] += 1

    def target_deck(self, masks, aliases):
        """Reuse source wires at sites with a forced arc and apply the destination masks."""
        formula = self.formula
        rows = []
        for mask, source in zip(masks, aliases, strict=True):
            if source is None:
                rows.append(self.masked_deck([mask]).bits(0))
                continue
            self.topology["aliased_suffix_slots"] += 1
            values = list(members(mask))
            if not values:
                formula.add()
            row = []
            for i, old in enumerate(source):
                signs = {bool(glyph & (1 << i)) for glyph in values}
                if len(signs) == 1:
                    constant = TRUE if signs.pop() else FALSE
                    formula.equality(TRUE, old, constant)
                    row.append(constant)
                else:
                    row.append(old)
            for glyph in range(self.n):
                if not (mask & (1 << glyph)):
                    formula.add(*(-lit if glyph & (1 << i) else lit for i, lit in enumerate(row)))
            rows.append(row)
        return Deck(formula, self.n, bits=rows)


class CompiledWindow:
    def __init__(self, solver, case, root, seed, window):
        self.solver, self.seed, self.window = solver, seed, sorted(window)
        solver.configure({"seed": SEED})
        text = seed["plaintext"]
        self.encoding = WindowEncoding(solver, case, root, text, window)
        self.formula = self.encoding.formula
        self.values = ProjectedModel(FixedValues(solver))
        self.choices = [self.encoding.letters[self.encoding.paths[j][i+1]] for j, i in self.window]
        phases = [choices.get(text[j][i], FALSE) for choices, (j, i) in zip(self.choices, self.window)]
        key = key_literals(self.encoding, seed)
        assert FALSE not in key and FALSE not in phases
        solver.set_phases([*self.formula.phases, *key, *(lit for lit in phases if lit != TRUE)])
        self.outside = [(j, i) for j, row in enumerate(text) for i in range(len(row))
                        if (j, i) not in window]
        self.metrics = dict(cnf=self.formula.counts(), propagation=self.encoding.domains.stats,
                            topology=dict(self.encoding.topology))

    def decode(self):
        candidate, _ = decode(self.encoding, self.values)
        assert all(candidate["plaintext"][j][i] == self.seed["plaintext"][j][i] for j, i in self.outside)
        return candidate

    def block(self, text):
        self.formula.add(*(-choices.get(text[j][i], FALSE)
                           for choices, (j, i) in zip(self.choices, self.window, strict=True)))

    def neighbors(self, deadline, limit, *, include_seed=False):
        if not include_seed:
            self.block(self.seed["plaintext"])
        found = 0
        while deadline is None or awake() < deadline:
            if deadline is None:
                result = self.solver.solve()
            else:
                self.solver.conf_budget(120)
                self.solver.dec_budget(12000)
                result = self.solver.solve_limited()
            if result is False:
                return "exhausted"
            if result is True:
                key = self.decode()
                yield key
                found += 1
                if limit and found == limit:
                    return "text_limit"
                self.block(key["plaintext"])
        return "query_cap"
