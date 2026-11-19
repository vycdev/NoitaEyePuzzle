"""Exact card transport through the two transpositions of an L1249 move."""
from dataclasses import dataclass

from cg1426_pool import ThinPool, low_crib
from cs1464_engine import BlockPool, blocks_present, layout as old_layout
from sc1409_replay_sat import FALSE, TRUE, members
from sc1409_sat import Deck

STOCK_LINKS = 192
DESIGN = dict(
    method="Bit decks and shared canonical two-transposition factors",
    prefix="Retain root glyph masks on bits. Incoming transport implies the full deck permutation.",
    sparse_move="Direct guarded bit copies when at most 10 arcs per card in total.",
    suffix="Select the current letter's four endpoint codes, then copy only through two swaps.",
    compatibility="Small opening-only formulas keep stock prefix transport and the first 192 suffix links.",
    learned_database="Same CaDiCaL configuration and search loop",
    reason="Profiling puts the dominant cost in input deck transport and routing, including lazy expansion.",
)


@dataclass
class Endpoint:
    guards: dict[int, int]
    bits: list[int]


class CompactTransport:
    def __init__(self, *args):
        self.factors = {}
        super().__init__(*args)

    @property
    def label_width(self):
        return (self.n - 1).bit_length()

    def constant_endpoint(self, slot):
        width = self.label_width
        return Endpoint({slot: TRUE}, [TRUE if slot & (1 << b) else FALSE for b in range(width)])

    def factor(self, move):
        """Bind one shared factorization to each original move row."""
        if move in self.factors:
            return self.factors[move]
        n, formula = self.n, self.formula
        width = self.label_width
        if all(len(row) == 1 for row in move.inverse):
            row = [(old - 1) % n for old in move.selected(set(), inverse=True)]
            changed = [i for i, old in enumerate(row) if old != i]
            indices = [0] * 4
            if changed:
                # Undo the last swap at the largest affected index. The two
                # remaining affected indices are the first swap.
                d = max(changed)
                c = row.index(d)
                row[c], row[d] = row[d], row[c]
                a, b = (i for i, old in enumerate(row) if old != i)
                assert a < b < d and c < d
                indices = [a, b, c, d]
            factors = [self.constant_endpoint(slot) for slot in indices]
        else:
            with formula.section("move_factorization"):
                factors = []
                for _ in range(4):
                    guards = {i: formula.fresh() for i in range(n)}
                    formula.exactly_one(list(guards.values()))
                    factors.append(Endpoint(guards, formula.bits(guards, width)))

                active = formula.fresh()
                diagonals = [move.inverse[i].get((i + 1) % n, FALSE) for i in range(n)]
                for lit in diagonals:
                    formula.add(active, lit)
                formula.add(-active, *(-lit for lit in diagonals))
                for endpoint in factors:
                    formula.add(active, endpoint.guards[0])
                # The larger endpoints are in insertion order. Every
                # triangle and every pair of disjoint swaps has exactly
                # one such ordered factorization, in both cycle directions.
                for left, right in ((0, 1), (2, 3), (1, 3)):
                    for i in range(n):
                        for j in range(i + 1):
                            formula.add(-active, -factors[left].guards[i], -factors[right].guards[j])
                rotation = [self.constant_endpoint((i + 1) % n).bits for i in range(n)]
                targets = [move.bits(True, i) for i in range(n)]
                self.transfer(rotation, targets, factors)

        self.factors[move] = factors
        return factors

    def transfer(self, source, target, factors):
        intermediate = self.swap(source, factors[0], factors[1])
        self.swap(intermediate, factors[2], factors[3], target)

    def swap(self, source, first, second, target=None):
        formula = self.formula
        if len(first.guards) == len(second.guards) == 1:
            a, = first.guards
            b, = second.guards
            permuted = list(source)
            permuted[a], permuted[b] = permuted[b], permuted[a]
            if target is None:
                return permuted
            for observed, desired in zip(permuted, target, strict=True):
                for old, new in zip(observed, desired, strict=True):
                    formula.equality(TRUE, old, new)
            return target

        width = len(source[0])
        values = []
        for endpoint in (first, second):
            picked = [formula.fresh() for _ in range(width)]
            for site, selected in endpoint.guards.items():
                for old, value in zip(source[site], picked, strict=True):
                    formula.equality(selected, old, value)
            values.append(picked)
        if target is None:
            target = [[formula.fresh() for _ in range(width)] for _ in source]
        for site, (before, after) in enumerate(zip(source, target, strict=True)):
            a = first.guards.get(site, FALSE)
            b = second.guards.get(site, FALSE)
            for old, new, value_a, value_b in zip(before, after, *values, strict=True):
                formula.equality(a, new, value_b)
                formula.equality(b, new, value_a)
                formula.add(a, b, -old, new)
                formula.add(a, b, old, -new)
        return target

    def select_factors(self, choices):
        if len(choices) == 1:
            return self.factor(self.moves[next(iter(choices))])
        formula = self.formula
        selected = [(guard, self.factor(self.moves[x])) for x, guard in choices.items()]
        factors = []
        with formula.section("suffix_route"):
            for index in range(4):
                endpoints = [row[index] for _, row in selected]
                bits = []
                for column in zip(*(e.bits for e in endpoints), strict=True):
                    if len(set(column)) == 1:
                        bits.append(column[0])
                    else:
                        bit = formula.fresh()
                        for (guard, _), value in zip(selected, column, strict=True):
                            formula.equality(guard, bit, value)
                        bits.append(bit)
                sites = sorted(set().union(*(e.guards for e in endpoints)))
                guards = dict(self.route_guards(bits, sites, TRUE, len(bits) - 1))
                factors.append(Endpoint(guards, bits))
        return factors

    def move_deck(self, source, destination, move):
        # Direct clauses are smaller for tightly propagated move rows.
        if sum(map(len, move.inverse)) <= 10 * self.n:
            for new, row in enumerate(move.inverse):
                for old, guard in row.items():
                    for before, after in zip(source.bits(old), destination.bits(new), strict=True):
                        self.formula.equality(guard, before, after)
            self.topology["compact_direct_links"] += 1
        else:
            self.transfer(self.rotated(source), self.deck_bits(destination), self.factor(move))
            self.topology["compact_swap_links"] += 1

    def deck_bits(self, deck):
        return [deck.bits(i) for i in range(self.n)]

    def rotated(self, deck):
        return [deck.bits((i + 1) % self.n) for i in range(self.n)]

    def compact_suffix(self, edge, choices):
        if len(choices) == 1 and self.constant_route[next(iter(choices))] is not None:
            return super().suffix_transport(edge, choices)
        source = self.decks[edge[:-1]]
        with self.formula.section("suffix_transport"):
            target = Deck(self.formula, self.n)
            if len(choices) == 1:
                self.move_deck(source, target, self.moves[next(iter(choices))])
            else:
                factors = self.select_factors(choices)
                self.transfer(self.rotated(source), self.deck_bits(target), factors)
                self.topology.update(compact_swap_links=1, mux_routes=1)
        self.decks[edge] = target
        self.topology["suffix_links"] += 1


class CompactSuffixPool(CompactTransport, ThinPool):
    def suffix_transport(self, edge, choices):
        if self.topology["suffix_links"] < self.stock_links:
            return super().suffix_transport(edge, choices)
        return self.compact_suffix(edge, choices)


class CompactPool(CompactTransport, BlockPool):
    """Use bit decks for a prefix because transport proves their distinctness."""
    def masked_deck(self, masks):
        formula = self.formula
        width = self.label_width
        rows = []
        for mask in masks:
            values = list(members(mask))
            if not values:
                formula.add()
                rows.append([FALSE] * width)
                continue
            bits = []
            for offset in range(width):
                signs = {bool(value & (1 << offset)) for value in values}
                bits.append((TRUE if signs.pop() else FALSE) if len(signs) == 1 else formula.fresh())
            # A transported deck contains only its initial glyphs, so there
            # is no need to forbid bit codes outside the glyph alphabet here.
            for value in range(self.n):
                if not (mask & (1 << value)):
                    formula.add(*(-bit if value & (1 << offset) else bit
                                  for offset, bit in enumerate(bits)))
            rows.append(bits)
        return Deck(formula, self.n, bits=rows)

    def build_prefix(self, domains):
        # The native masks follow first occurrence of each plaintext-prefix
        # node. Constant routes alias the original wires in a different order.
        formula, n = self.formula, self.n
        text_nodes, paths = {(): ()}, [()]
        slots, bases = {(): tuple(range(n))}, {(): ()}
        masks_by_base = {(): list(domains[:n])}
        links = []
        for crib, path in zip(self.case.crib, self.paths, strict=True):
            text = ()
            length = next((i for i, x in enumerate(crib) if x is None), len(crib))
            for time, letter in enumerate(crib[:max(0, length - 1)]):
                parent, child = path[time:time + 2]
                text += (letter,)
                if text in text_nodes:
                    if text_nodes[text] != child:
                        formula.add()
                    continue
                text_nodes[text] = child
                state = len(paths)
                masks = domains[state * n:(state + 1) * n]
                assert len(masks) == n and child not in slots
                route = self.constant_route[letter]
                if route is None:
                    base = child
                    slots[child] = tuple(range(n))
                    masks_by_base[base] = list(masks)
                    links.append((parent, child, letter))
                else:
                    base = bases[parent]
                    slots[child] = tuple(slots[parent][old] for old in route)
                    for index, reference in enumerate(slots[child]):
                        masks_by_base[base][reference] &= masks[index]
                paths.append(child)
                bases[child] = base
        assert len(domains) == n * len(paths)

        with formula.section("prefix_deck"):
            for slot, mask in enumerate(masks_by_base[()]):
                for glyph, lit in self.names.forward[slot].items():
                    if not (mask & (1 << glyph)):
                        formula.add(-lit)
            decks = {node: self.masked_deck(masks) for node, masks in masks_by_base.items() if node}
            decks[()] = Deck(formula, n, self.names)
        self.decks = {path: decks[bases[path]].permuted(slots[path]) for path in paths}
        self.letters = {}
        self.topology.update(prefix_decks=len(decks), prefix_states=len(paths), prefix_links=len(links))
        for parent, child, letter in links:
            with formula.section("prefix_transport"):
                self.move_deck(self.decks[parent], self.decks[child], self.moves[letter])

    def suffix_transport(self, edge, choices):
        return self.compact_suffix(edge, choices)


def compact_layout(mode, case, root):
    assert mode == "adaptive"
    return CompactPool, (0,), {}, True, dict(mode=mode, transport="two_swaps",
                                             prefix="bit_decks", stock_suffix_links=0)


def lean_layout(mode, case, root):
    assert mode == "adaptive"
    if case.n > 7 and low_crib(case) and not blocks_present(case):
        _, _, options, project, policy = old_layout(mode, case, root)
        if not policy["sparse_prefix"]:
            return CompactSuffixPool, (STOCK_LINKS,), options, project, dict(
                policy, transport="two_swaps_after_stock", stock_suffix_links=STOCK_LINKS)
    return compact_layout(mode, case, root)
