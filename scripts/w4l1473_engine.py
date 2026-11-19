"""Optional move-type channels for the compact synthetic W4 clause engine."""
from itertools import pairwise
from pathlib import Path
import sys
from unittest.mock import patch

from cl1466_engine import load_case
from cl1466_lean import Endpoint, lean_layout
import cs1464_engine as engine
import sc1409_sat
from sc1409_replay_io import read
from sc1409_replay_sat import FALSE, TRUE, Permutation, awake, members
from w4c1471_engine import W4Pool, canonical_swaps, solve as legacy_solve
from w4c1471_grade import w4_physical
from w4l1473_moves import FOUR_CYCLE, IDENTITY, RUNGS, SWAP, TRIANGLE, TWO_SWAPS, move_type


def push_arcs(move, n):
    """Alias the existing permutation's literals after undoing its rotation.

    arcs[i][j] means the move alone sends the card at position i to j.
    The inherited swap transport constrains the same literals through bits.
    """
    return [move.forward[(i + 1) % n] for i in range(n)]


def narrow_key_variables(formula, case, root):
    """Expose the pinned L1249 shape literals without changing its clauses."""
    # Keep the pinned allocation and order for the runnable replay. Forbidden
    # choices are constant false, so the old three-way selector is five-way.
    n = case.n
    names = Permutation(formula, root[case.a*n:(case.a + 1)*n])
    moves = []
    for x in range(case.a):
        masks = [0] * n
        for new, mask in enumerate(root[x*n:(x + 1)*n]):
            for old in members(mask):
                masks[old] |= 1 << new
        move = Permutation(formula, masks)
        move.arcs = push_arcs(move, n)
        moves.append(move)
        if all(mask.bit_count() == 1 for mask in masks):
            row = [(old - 1) % n for old in move.selected(set(), inverse=True)]
            kind = move_type(row)
            assert kind in RUNGS["A"]
            move.types = [TRUE if t == kind else FALSE for t in range(5)]
            continue
        diagonal = [move.arcs[i].get(i, FALSE) for i in range(n)]
        formula.phases += [lit for lit in diagonal if lit > 1]
        identity, triangle, swaps = [formula.fresh() for _ in range(3)]
        move.types = [identity, FALSE, triangle, swaps, FALSE]
        formula.exactly_one([identity, triangle, swaps])
        formula.phases.append(identity)
        for lit in diagonal:
            formula.add(-identity, lit)
        formula.guarded_count([-lit for lit in diagonal], 3, triangle)
        formula.guarded_count([-lit for lit in diagonal], 4, swaps)
        for old, arcs in enumerate(move.forward):
            src = (old - 1) % n
            for dest, lit in arcs.items():
                if src != dest:
                    reverse = move.arcs[dest].get(src, FALSE)
                    formula.add(-swaps, -lit, reverse)
                    formula.add(-triangle, -lit, -reverse)
    return names, moves


def channel_types(formula, move, n, factors, rung):
    """Couple five one-hot shapes to canonical swap activity and push arcs."""
    move.arcs = push_arcs(move, n)
    move.types = [formula.fresh() if kind in RUNGS[rung] else FALSE for kind in range(5)]
    formula.exactly_one([lit for lit in move.types if lit != FALSE])
    if all(len(row) == 1 for row in move.inverse):
        row = [(old - 1) % n for old in move.selected(set(), inverse=True)]
        formula.add(move.types[move_type(row)])
        return

    inactive = [right.guards[0] for right in factors[1::2]]
    by_depth = [
        move.types[IDENTITY], move.types[SWAP], None, move.types[FOUR_CYCLE],
    ]
    swaps_needed = (0, 1, 2, 2, 3)
    for kind in RUNGS[rung]:
        guard = move.types[kind]
        depth = swaps_needed[kind]
        if depth:
            formula.add(-guard, -inactive[depth - 1])
        if depth < len(inactive):
            formula.add(-guard, inactive[depth])
    # Reverse channels for the three unique depths. Depth two selects either
    # a triangle (no reversed arc) or a pair of swaps (all reversed arcs).
    for depth, guard in enumerate(by_depth):
        if guard in (None, FALSE):
            continue
        terms = [] if depth == 0 else [inactive[depth - 1]]
        if depth < len(inactive):
            terms.append(-inactive[depth])
        formula.add(*terms, guard)

    for i, arcs in enumerate(move.arcs):
        for j, arc in arcs.items():
            if i == j:
                continue
            reverse = move.arcs[j].get(i, FALSE)
            formula.add(-move.types[IDENTITY], -arc)
            formula.add(-move.types[SWAP], -arc, reverse)
            formula.add(-move.types[TWO_SWAPS], -arc, reverse)
            formula.add(-move.types[TRIANGLE], -arc, -reverse)
            formula.add(-move.types[FOUR_CYCLE], -arc, -reverse)


class ChannelledPool(W4Pool):
    def __init__(self, formula, case, root, rung):
        self.rung = rung
        self.depth = 2 if rung == "B" else 3
        super().__init__(formula, case, root)

    def factor(self, move):
        if move in self.factors:
            return self.factors[move]
        if all(len(row) == 1 for row in move.inverse):
            row = [(old - 1) % self.n for old in move.selected(set(), inverse=True)]
            factors = [self.constant_endpoint(site)
                       for pair in canonical_swaps(row)[:self.depth] for site in pair]
        else:
            with self.formula.section("move_factorization"):
                factors = self.factor_unknown(move)
        with self.formula.section("move_type_channel"):
            channel_types(self.formula, move, self.n, factors, self.rung)
        self.factors[move] = factors
        return factors

    def factor_unknown(self, move):
        if self.depth == 3:
            return super().factor_unknown(move)
        return self.factor_two(move)

    def factor_two(self, move):
        """The W4 factors with the forbidden third swap omitted."""
        n, formula = self.n, self.formula
        endpoints = []
        for _ in range(4):
            guards = {i: formula.fresh() for i in range(n)}
            formula.exactly_one(list(guards.values()))
            endpoints.append(Endpoint(guards, formula.bits(guards, (n - 1).bit_length())))
        pairs = list(zip(endpoints[::2], endpoints[1::2], strict=True))
        for left, right in pairs:
            formula.add(-right.guards[0], left.guards[0])
            formula.phases.append(right.guards[0])
            for r in range(1, n):
                for l in range(r, n):
                    formula.add(-right.guards[r], -left.guards[l])
            for site, moved in enumerate(move.moved):
                if site:
                    formula.add(-right.guards[site], moved)
                    formula.add(-left.guards[site], moved)
                else:
                    formula.add(right.guards[0], -left.guards[0], moved)
        for (_, before), (_, after) in pairwise(pairs):
            for r in range(1, n):
                formula.add(-after.guards[r], -before.guards[0])
                for b in range(r, n):
                    formula.add(-after.guards[r], -before.guards[b])
        rotation = [self.constant_endpoint((i + 1) % n).bits for i in range(n)]
        self.transfer(rotation, [move.bits(True, i) for i in range(n)], endpoints)
        return endpoints


def ladder_layout(rung, mode, case, root):
    if rung == "A":
        pool, args, options, project, policy = lean_layout(mode, case, root)
        return pool, args, options, project, dict(policy, move_type_channel=True, rung=rung)
    assert mode == "adaptive" and rung in ("B", "C")
    return ChannelledPool, (rung,), {}, True, dict(
        mode=mode, transport="canonical_swaps", max_swaps=2 if rung == "B" else 3,
        move_type_channel=True, rung=rung, support_max=4, stock_suffix_links=0,
    )


def solve(case, root, output, deadline, limit, started, invoked, rung):
    def layout(mode, packet, domains):
        return ladder_layout(rung, mode, packet, domains)

    def physical(packet, key, text, names, moves):
        w4_physical(packet, key, text, names, moves)
        assert all(move_type(row) in RUNGS[rung] for row in key["T"])

    if rung == "A":
        with patch.object(sc1409_sat, "key_variables", narrow_key_variables), patch.object(engine, "layout", layout):
            engine.solve(case, root, output, deadline, limit, started, invoked, "adaptive")
    else:
        with patch.object(engine, "layout", layout), patch.object(engine, "physical", physical):
            engine.solve(case, root, output, deadline, limit, started, invoked, "adaptive")


if __name__ == "__main__":
    started = awake()
    command, packet, root_path, output, deadline, limit, invoked, *setting = sys.argv[1:]
    assert command == "solve"
    args = load_case(packet), read(root_path), Path(output), float(deadline), int(limit), started, float(invoked)
    if setting and setting[0] == "--move-types":
        assert len(setting) == 2
        solve(*args, setting[1])
    else:
        legacy_solve(*args, setting[0] if setting else "W4")
