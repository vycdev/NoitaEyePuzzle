"""The jc1966-v2 join with a bounded, unknown space-move support size."""

from cm1959_model import Contradiction, ImpossibleCrib, pin_card, trie_crib
from jc1962_model import crib_geometry, crib_sites
from jl1966_model import IncrementalJoin, build as fixed_build, next_key, opening_tree


def move_domains(n, low, high, boards, edges):
    """Propagate the jc1966-v2 crib wires using both support bounds."""
    positions = set(range(n))
    domains = [positions.copy() for _ in positions]
    while True:
        previous = [row.copy() for row in domains]
        propagated = False
        for dest, (board, shift) in edges.items():
            before, after = boards[board], boards[dest]
            before_shifted = {(spot - shift) % n: glyph for spot, glyph in before.items()}
            lookup = {g: s for s, g in before_shifted.items()}
            for spot, glyph in after.items():
                if glyph in lookup:
                    domains[spot].intersection_update({lookup[glyph]})
                else:
                    domains[spot].difference_update(before_shifted)
        for dest, options in enumerate(domains):
            if not options:
                raise Contradiction("Crib boards leave a move destination without a source")
            if len(options) == 1:
                source = next(iter(options))
                for other in positions - {dest}:
                    domains[other].discard(source)
        for source in positions:
            eligible = [dest for dest, options in enumerate(domains) if source in options]
            if not eligible:
                raise Contradiction("Crib boards leave a move source without a destination")
            if len(eligible) == 1:
                domains[eligible[0]].intersection_update({source})

        forced = {d for d, options in enumerate(domains) if d not in options}
        possible = {d for d, options in enumerate(domains) if options - {d}}
        if len(forced) > high or len(possible) < low:
            raise Contradiction("Crib boards violate the space-move support bounds")
        if len(forced) == high:
            for d in positions - forced:
                domains[d].intersection_update({d})
        if len(possible) == low:
            for d in possible:
                domains[d].discard(d)

        fixed = [(d, next(iter(row))) for d, row in enumerate(domains) if len(row) == 1]
        for dest, (board, shift) in edges.items():
            before, after = boards[board], boards[dest]
            for d, source in fixed:
                slot = (source + shift) % n
                if slot in before:
                    propagated |= pin_card(after, d, before[slot])
                if d in after:
                    propagated |= pin_card(before, slot, after[d])
        if previous == domains and not propagated:
            return domains


class WidenedJoin(IncrementalJoin):
    def add_move(self, supplied):
        """Use the complements of optional diagonal literals as support indicators."""
        n, f = self.n, self.f
        low, high = self.width
        fixed = dict(supplied)
        occupied = set(fixed.values())
        if len(fixed) != len(supplied) or len(fixed) != len(occupied):
            raise Contradiction("Crib move arcs must form an injective partial permutation")
        forced = {x for x, y in supplied if x != y} | {y for x, y in supplied if x != y}
        arcs = [{fixed[x]: None} if x in fixed else
                {y: f.new() for y in range(n) if y not in occupied and (x != y or x not in forced)}
                for x in range(n)]
        for row in arcs:
            if None not in row.values():
                f.exactly_one(list(row.values()))
        for y in range(n):
            if y not in occupied:
                f.exactly_one([row[y] for row in arcs if y in row])
        optional = [row[x] for x, row in enumerate(arcs) if x not in fixed and x in row]
        always_moved = n - len(optional) - sum(x == y for x, y in supplied)
        if always_moved > high or always_moved + len(optional) < low:
            raise Contradiction("Fixed arcs violate the space-move support bounds")
        if high - always_moved < len(optional):
            f.cardinality([-lit for lit in optional], high - always_moved, equals=False)
        if low > always_moved:
            f.cardinality(optional, len(optional) - (low - always_moved), equals=False)
        return arcs

    def shape(self):
        return dict(super().shape(), engine="ws1993-v1", support_bounds=list(self.width))


def build(case, mode="first"):
    low, high = case["width"]
    if not 0 <= low <= high <= case["n"]:
        raise ValueError("Invalid support range")
    if low == high:
        return fixed_build(dict(case, width=low), mode)
    cells, paths, internal = opening_tree(case["ciphertext"])
    try:
        labels = trie_crib(dict(case, sites=range(case["reader_count"])), paths)
        boards, edges = crib_geometry(cells, labels, case["reader_count"] - 1)
        domains, origin, delta, fixed = crib_sites(case, boards)
        moves = move_domains(case["n"], low, high, fixed, edges)
        # The crib move pass propagates fixed cards into the same boards consumed by the join.
        return WidenedJoin(case, (cells, paths, internal, labels, boards, edges),
                           (domains, origin, delta, fixed, moves), mode)
    except Contradiction as error:
        return ImpossibleCrib(error)
