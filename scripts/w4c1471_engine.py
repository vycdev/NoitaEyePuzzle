"""Compact exact clause search for synthetic W4 and L1249 card puzzles."""
from itertools import pairwise
from pathlib import Path
import sys
from unittest.mock import patch

from pysat.card import CardEnc, EncType

from cl1466_engine import load_case
from cl1466_lean import CompactPool, Endpoint, lean_layout
import cs1464_engine as engine
from sc1409_replay_io import read
from sc1409_replay_sat import FALSE, TRUE, Permutation, members
import sc1409_sat
from w4c1471_grade import w4_physical
from w4c1471_watch import awake

SWAPS = 3


def canonical_swaps(row):
    """Peel the largest displaced site, then reverse and pad the swaps."""
    row = list(row)
    swaps = []
    for right in range(len(row) - 1, -1, -1):
        if row[right] != right:
            left = row.index(right)
            assert left < right
            row[left], row[right] = row[right], row[left]
            swaps.append((left, right))
    assert len(swaps) <= SWAPS
    return list(reversed(swaps)) + [(0, 0)] * (SWAPS - len(swaps))


def support_bound(formula, move, n):
    """A moved destination is exactly an off-diagonal unadvanced pull."""
    moved = [-move.inverse[i].get((i + 1) % n, FALSE) for i in range(n)]
    budget = 4 - moved.count(TRUE)
    free = [lit for lit in moved if abs(lit) > 1]
    if budget < 0:
        formula.add()
    elif budget < len(free):
        bound = CardEnc.atmost(free, bound=budget, top_id=formula.variables,
                              encoding=EncType.seqcounter)
        for _ in range(bound.nv - formula.variables):
            formula.fresh()
        for clause in bound.clauses:
            formula.add(*clause)
    formula.phases.extend(-lit for lit in free)
    return moved


def w4_key_variables(formula, case, root):
    n, a = case.n, case.a
    assert len(case.readers) == a and len(set(case.readers)) == a
    with formula.section("name_permutation"):
        masks = list(root[a*n:(a+1)*n])
        for slot, glyph in case.names.items():
            masks[slot] &= 1 << glyph
        names = Permutation(formula, masks)
    moves = []
    for x, reader in enumerate(case.readers):
        with formula.section("move_permutation"):
            outgoing = [0] * n
            for new, mask in enumerate(root[x*n:(x+1)*n]):
                for old in members(mask):
                    outgoing[old] |= 1 << new
            # Also enforce framing here. Root constraints supply pruning.
            for new in case.readers:
                outgoing[reader] &= ~(1 << new)
            for old in range(n):
                if x == 0:
                    outgoing[old] &= 1 << ((old - 1) % n)
                if x in case.moves:
                    outgoing[old] &= 1 << case.moves[x].index((old - 1) % n)
            move = Permutation(formula, outgoing)
        with formula.section("move_support"):
            move.moved = support_bound(formula, move, n)
        moves.append(move)
    return names, moves


class W4Pool(CompactPool):
    def __init__(self, formula, case, root):
        # The old constructor builds the shared ciphertext trie and deck
        # graph. Only its key law changes, for this single-threaded setup.
        with patch.object(sc1409_sat, "key_variables", w4_key_variables):
            super().__init__(formula, case, root, 0)
        for move in self.moves:
            self.factor(move)

    def factor(self, move):
        if move not in self.factors:
            if all(len(row) == 1 for row in move.inverse):
                row = [(old - 1) % self.n for old in move.selected(set(), inverse=True)]
                endpoints = [self.constant_endpoint(site)
                             for pair in canonical_swaps(row) for site in pair]
            else:
                with self.formula.section("move_factorization"):
                    endpoints = self.factor_unknown(move)
            self.factors[move] = endpoints
        return self.factors[move]

    def factor_unknown(self, move):
        n, formula = self.n, self.formula
        width = (n - 1).bit_length()
        endpoints = []
        for _ in range(2 * SWAPS):
            guards = {i: formula.fresh() for i in range(n)}
            formula.exactly_one(list(guards.values()))
            endpoints.append(Endpoint(guards, formula.bits(guards, width)))
        pairs = list(zip(endpoints[::2], endpoints[1::2], strict=True))
        for left, right in pairs:
            # Upper endpoint zero means (0, 0). Active swaps have left < right.
            formula.add(-right.guards[0], left.guards[0])
            formula.phases.append(right.guards[0])
            for r in range(1, n):
                for l in range(r, n):
                    formula.add(-right.guards[r], -left.guards[l])
        for (_, before), (_, after) in pairwise(pairs):
            # Positive upper endpoints are strictly increasing; padding is last.
            for r in range(1, n):
                formula.add(-after.guards[r], -before.guards[0])
                for b in range(r, n):
                    formula.add(-after.guards[r], -before.guards[b])

        # Distinct, increasing upper endpoints form a forest, so every
        # touched vertex is moved. The reverse direction follows from transport.
        for left, right in pairs:
            for site, moved in enumerate(move.moved):
                if site:
                    formula.add(-right.guards[site], moved)
                    formula.add(-left.guards[site], moved)
                else:
                    formula.add(right.guards[0], -left.guards[0], moved)

        rotation = [self.constant_endpoint((i + 1) % n).bits for i in range(n)]
        targets = [move.bits(True, i) for i in range(n)]
        self.transfer(rotation, targets, endpoints)
        return endpoints

    def transfer(self, source, target, factors):
        for left, right in zip(factors[:-2:2], factors[1:-2:2], strict=True):
            source = self.swap(source, left, right)
        self.swap(source, *factors[-2:], target)

    def select_factors(self, choices):
        if len(choices) == 1:
            return self.factor(self.moves[next(iter(choices))])
        formula = self.formula
        selected = [(guard, self.factor(self.moves[x])) for x, guard in choices.items()]
        factors = []
        with formula.section("suffix_route"):
            for endpoints in zip(*(row for _, row in selected), strict=True):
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


def w4_layout(mode, case, root):
    assert mode == "adaptive"
    return W4Pool, (), {}, True, dict(mode=mode, transport="three_canonical_swaps",
                                     support_max=4, prefix="bit_decks", stock_suffix_links=0)


def solve(case, root, output, deadline, limit, started, invoked, law):
    if law == "L1249":
        with patch.object(engine, "layout", lean_layout):
            engine.solve(case, root, output, deadline, limit, started, invoked, "adaptive")
    else:
        assert law == "W4"
        with patch.object(engine, "layout", w4_layout), patch.object(engine, "physical", w4_physical):
            engine.solve(case, root, output, deadline, limit, started, invoked, "adaptive")


if __name__ == "__main__":
    started = awake()
    command, packet, root_path, output, deadline, limit, invoked, law = sys.argv[1:]
    assert command == "solve"
    solve(load_case(packet), read(root_path), Path(output),
          float(deadline), int(limit), started, float(invoked), law)
