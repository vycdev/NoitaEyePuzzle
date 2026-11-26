"""Restrict the frozen W4 proposal and reader to the L1249 move law."""

from contextlib import contextmanager
import ctypes
from math import comb
from unittest.mock import patch

import wr1784_rule as w4


def shape(row):
    """Check the cycle type of a permutation with at most four moved sites."""
    moved = [site for site, old in enumerate(row) if site != old]
    return len(moved) in (0, 3) or (
        len(moved) == 4 and all(row[row[site]] == site for site in moved))


def build_rank_source(source):
    from w83_1758_build import replace_once

    return replace_once(source, "        if (row == size) {\n            offer(score, size);",
                        """        if (row == size) {
            if (size == 2) return;
            if (size == 4) {
                for (int i = 0; i < size; ++i) {
                    const auto reverse = std::find(perm.begin(), perm.begin() + size, images[i]);
                    if (images[reverse - perm.begin()] != perm[i]) return;
                }
            }
            offer(score, size);""").replace(
                "size >= 2 && competitive(score_bound)", "size >= 3 && competitive(score_bound)").replace(
                "common > 0 ? upto : 2; size >= 2", "common > 0 ? upto : 3; size >= 3")


def ranking(packet):
    # The frozen adapter sets up the identical weights, masks and row validator.
    import numpy as np
    import wt1694_solver

    known_bans = w4.ranking(packet)
    original_init = wt1694_solver.NativeRanking.__init__
    ints = np.ctypeslib.ndpointer(np.intc, flags="C_CONTIGUOUS")
    doubles = np.ctypeslib.ndpointer(np.float64, flags="C_CONTIGUOUS")
    native = ctypes.CDLL(str(w4.ASSETS / "ml1870-rank.dylib")).w83_rank
    native.argtypes = [ctypes.c_int, ctypes.c_int, ctypes.c_int, ints, ctypes.c_int,
                       ctypes.c_int, doubles, ctypes.c_int, ints]
    native.restype = ctypes.c_int

    def rank(n, letter, sites, a, weights, limit, mode, seed, truth, output, count):
        assert mode == 0 and n == 83 and 0 < limit <= 128
        forbidden_sites = np.asarray([sites[y] for y in known_bans[letter]], dtype=np.intc)
        total = 1 if letter == 0 else (
            1 + 2 * comb(n, 3) + 3 * comb(n, 4) -
            len(forbidden_sites) * ((n - 2) + comb(n - 2, 2)))
        count._obj.value = total
        width = 4
        size = native(n, width, letter, forbidden_sites, len(forbidden_sites),
                      (sites[letter] - 1) % n, weights, min(limit, total), output)
        assert size == min(limit, total)
        return size

    def init(self):
        original_init(self)
        self.rank = rank

    wt1694_solver.NativeRanking.__init__ = init
    return known_bans


def restrict_shape(formula, move, n):
    from sc1409_replay_sat import FALSE

    diagonal = [row.get((dest + 1) % n, FALSE) for dest, row in enumerate(move.inverse)]
    if all(len(row) == 1 for row in move.inverse):
        fixed = [(next(iter(row)) - 1) % n for row in move.inverse]
        if not shape(fixed):
            formula.add()
        return

    identity, triangle, swaps = [formula.fresh() for _ in range(3)]
    formula.exactly_one([identity, triangle, swaps])
    for lit in diagonal:
        formula.add(-identity, lit)
    formula.guarded_count([-lit for lit in diagonal], 3, triangle)
    formula.guarded_count([-lit for lit in diagonal], 4, swaps)
    for dest, row in enumerate(move.inverse):
        for old, arc in row.items():
            src = (old - 1) % n
            if dest != src:
                reverse = move.inverse[src].get((dest + 1) % n, FALSE)
                formula.add(-swaps, -arc, reverse)


@contextmanager
def install():
    from s83_1739_work import replace
    import sc1409_sat
    import wr1784_repair

    w4_legal, w4_exact, w4_rank, w4_replay = w4.row_legal, w4.exact, w4.ranking, w4.physical

    def legal(row, x, sites, n, known_bans=()):
        return w4_legal(row, x, sites, n, known_bans) and shape(row)

    def physical(packet, key, **options):
        assert all(shape(row) for row in key["T"])
        return w4_replay(packet, key, **options)

    @contextmanager
    def exact():
        with w4_exact():
            w4_variables = sc1409_sat.key_variables

            def variables(formula, case, root):
                names, moves = w4_variables(formula, case, root)
                for move in moves:
                    restrict_shape(formula, move, case.n)
                return names, moves

            with patch.object(sc1409_sat, "key_variables", variables):
                yield

    options = replace(wr1784_repair.options, (
        ("    counts = range(min(4 - len(mandatory), len(optional)) + 1)",
         "    counts = [extra for extra in range(min(4 - len(mandatory), len(optional)) + 1)\n"
         "              if len(mandatory) + extra != 2]"),
        (
        "                rows.append(row)",
        "                if not shape(row):\n                    continue\n                rows.append(row)"),))
    options.__globals__["shape"] = shape

    def narrowed_rank(packet):
        with patch.object(w4, "ranking", w4_rank):
            return ranking(packet)

    with patch.multiple(w4, row_legal=legal, exact=exact, ranking=narrowed_rank, physical=physical), \
         patch.object(wr1784_repair, "options", options):
        yield


def check_exact():
    """Exhaust all seven-card rows against the actual symbolic shape clauses."""
    from itertools import permutations
    from pysat.solvers import Solver
    from sc1409_replay_sat import Formula, Permutation

    n = 7
    with Solver(name="cadical195") as solver:
        formula = Formula(solver)
        move = Permutation(formula, [(1 << n) - 1] * n)
        restrict_shape(formula, move, n)
        admitted = 0
        for row in permutations(range(n)):
            pins = [move.inverse[dest][(old + 1) % n] for dest, old in enumerate(row)]
            verdict = solver.solve(assumptions=pins)
            # Independent cycle-type reference, using connected components.
            seen, cycles = set(), []
            for start in range(n):
                size, node = 0, start
                while node not in seen:
                    seen.add(node)
                    size += 1
                    node = row[node]
                if size > 1:
                    cycles.append(size)
            assert verdict == (sorted(cycles) in ([], [3], [2, 2])) == shape(row)
            admitted += verdict
        assert admitted == 1 + 2 * comb(n, 3) + 3 * comb(n, 4)
    return dict(checked=5040, admitted=admitted)
