"""Keep eager planes and refine the remaining guarded deck copies on demand."""
from dataclasses import dataclass

from cg1426_pool import ProjectedModel
from dc1483_lean import CompactPool
from pysat.solvers import Cadical300
from sc1409_replay_sat import FALSE, TRUE
from sc1409_sat import Deck, FixedValues


@dataclass
class DeferredCopy:
    before: list
    after: list
    choices: dict
    known_move: object
    family: str


class CompactCopyPool(CompactPool):
    def __init__(self, *args):
        self.deferred_copies = []
        super().__init__(*args)

    @property
    def eager_width(self):
        return 2 if self.n > 64 else self.label_width - 1

    def sparse_transfer(self, before, after, factors, choices, move):
        width = self.eager_width
        self.transfer([row[:width] for row in before], [row[:width] for row in after], factors)
        formula = self.formula
        for site, (source, target) in enumerate(zip(before, after, strict=True)):
            if move is not None:
                guard = move.inverse[site].get((site + 1) % self.n, FALSE)
                for left, right in zip(source[width:], target[width:], strict=True):
                    formula.equality(guard, left, right)
            else:
                endpoints = tuple(dict.fromkeys(f.guards.get(site, FALSE) for f in factors))
                for left, right in zip(source[width:], target[width:], strict=True):
                    if left != right:
                        formula.add(*endpoints, -left, right)
                        formula.add(*endpoints, left, -right)
        self.deferred_copies.append(DeferredCopy(before, after, choices, move, formula.family))
        self.topology["compact_swap_links"] += 1

    def use_direct(self, move):
        return sum(map(len, move.inverse)) <= 10 * self.n

    def move_deck(self, source, destination, move):
        if self.use_direct(move):
            return super().move_deck(source, destination, move)
        before, after = self.rotated(source), self.deck_bits(destination)
        self.sparse_transfer(before, after, self.factor(move), {}, move)

    def compact_suffix(self, edge, choices):
        if len(choices) == 1:
            return super().compact_suffix(edge, choices)
        with self.formula.section("suffix_transport"):
            source, target = self.decks[edge[:-1]], Deck(self.formula, self.n)
            factors = self.select_factors(choices)
            self.sparse_transfer(self.rotated(source), self.deck_bits(target), factors, choices, None)
        self.decks[edge] = target
        self.topology.update(suffix_links=1, mux_routes=1)

    def refinements(self, values):
        """Collect violated equality pairs before changing the native model."""
        width, n = self.eager_width, self.n
        routes, pending = {}, []
        for copy in self.deferred_copies:
            move, chosen = copy.known_move, TRUE
            if move is None:
                letter, chosen = next((x, lit) for x, lit in copy.choices.items() if lit in values)
                move = self.moves[letter]
            if move not in routes:
                route = move.selected(values, inverse=True)
                routes[move] = (route, [site for site, old in enumerate(route) if old != (site + 1) % n])
            route, changed = routes[move]
            # The identity's suffix factors are all at site zero. Its default
            # copy is deferred there even though the physical arc is diagonal.
            sites = [0] if not changed and copy.known_move is None else changed
            for site in sites:
                old = route[site]
                arc = move.inverse[site][old]
                for left, right in zip(copy.before[(old - 1) % n][width:], copy.after[site][width:], strict=True):
                    if left != right and (left in values) != (right in values):
                        pending.append((copy.family, chosen, arc, left, right))
        return pending


def compact_layout(mode, case, root):
    assert mode == "adaptive"
    return CompactCopyPool, (0,), {}, True, {}


class CheckedCadical(Cadical300):
    """Give the frozen search loop only complete models of physical transport."""
    encoding = None
    projected = None

    def attach(self, encoding):
        self.encoding = encoding

    def check(self):
        if self.projected is None:
            self.projected = ProjectedModel(FixedValues(self))
        pending = self.encoding.refinements(self.projected)
        if not pending:
            return True
        formula = self.encoding.formula
        self.encoding.topology["transport_refinement_rounds"] += 1
        self.encoding.topology["transport_refined_equalities"] += len(pending)
        before = formula.clauses
        for family, chosen, arc, left, right in pending:
            with formula.section(family):
                guards = (-chosen, -arc) if chosen != arc else (-arc,)
                formula.add(*guards, -left, right)
                formula.add(*guards, left, -right)
        assert formula.clauses > before
        return False

    def solve(self, assumptions=()):
        while super().solve(assumptions=list(assumptions)):
            if self.check():
                return True
        return False

    def solve_limited(self, *args, **kwargs):
        result = super().solve_limited(*args, **kwargs)
        return None if result is True and not self.check() else result
