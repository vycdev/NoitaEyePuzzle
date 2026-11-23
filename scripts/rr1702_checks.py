"""Compare complete legal tiny move tuples with both repair-formula passes."""

from itertools import product
from math import prod
from pathlib import Path
from random import Random
import sys

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt
from ft1578_runtime import awake, write
from sc1409_replay_sat import TRUE
from wt1694_checks import literal_moves
from wt1694_solver import solver_for, stock

from rr1702_solver import check_certificate, pull_rows, restrict_root, top_two_gates, variant


def literal(case, menus):
    """Enumerate every tuple then read positions from a physically rotating deck."""
    n = case.n
    # Transform each literal row just once across the Cartesian product.
    pairs = [[(tuple(row), tuple((v + 1) % n for v in row)) for row in menu] for menu in menus]
    observations = [[(x, case.readers[x], glyph) for x, glyph in zip(line, body, strict=True)]
                    for line, body in zip(case.crib, case.ciphertext, strict=True)]
    identity = list(range(n))
    results = set()
    for options in product(*pairs):
        loc = [-1] * n
        names = [-1] * n
        for body in observations:
            deck = identity
            for x, reader, glyph in body:
                pos = deck[reader]
                before_name, before_loc = names[pos], loc[glyph]
                if before_name == -1 and before_loc == -1:
                    names[pos], loc[glyph] = glyph, pos
                elif before_name != glyph or before_loc != pos:
                    break
                deck = [deck[old] for old in options[x][1]]
            else:
                continue
            break
        else:
            results.add(tuple(item[0] for item in options))
    return results


def sat(case, root, rankings, freed, cut):
    rows = [rank[0] for rank in rankings]
    if cut == 1:
        root, _ = restrict_root(case, root, pull_rows(case, rows), freed)
        if root is None:
            return set()
    with solver_for(variant(case)) as solver:
        pool = stock.build(solver, case, root, variant(case))
        active = []
        if cut == 2:
            gates = top_two_gates(pool, rankings)
            active = [gate for x, gate in gates.items() if x not in freed]
        found = set()
        while solver.solve(assumptions=active):
            key, _ = stock.extract(pool, solver, "eager")
            check_certificate(case, key, rankings, freed, cut)
            sig = tuple(map(tuple, key["T"]))
            assert sig not in found
            found.add(sig)
            arcs = [pool.moves[x].inverse[new][(old + 1) % case.n]
                    for x, row in enumerate(key["T"]) for new, old in enumerate(row)]
            pool.formula.add(*(-arc for arc in arcs if arc != TRUE))
        return found


def audit(output):
    rng = Random(1702000)
    started = awake()
    results = []
    for n, a, k in ((11, 3, 1), (9, 4, 2), (7, 5, 3)):
        readers = [n * x // a for x in range(a)]
        banks = [list(literal_moves(n, x, readers)) for x in range(a)]
        assert all(len({tuple(row) for row in bank}) == len(bank) for bank in banks)
        freed, companion = tuple(range(1, k + 1)), a - 1
        planted = [rng.choice(bank) for bank in banks]
        q = rng.sample(range(n), n)
        text = [[*range(a), *[rng.randrange(a) for _ in range(15)]] for _ in range(3)]
        case = LayoutCase(n, a, {}, {0: planted[0]}, encrypt(text, q, planted, readers),
                          text, "-", "-", readers)
        root = toy_root(case)
        other = next(row for row in banks[companion] if row != planted[companion])
        # One restriction holds the companion at its true move. The other
        # allows a distinct companion along with the true one.
        rankings = [[row] for row in planted]
        rankings[companion].append(other)
        for x in freed:
            rankings[x] = [next(row for row in banks[x] if row != planted[x]), planted[x]]
        rows = []
        for cut in (1, 2):
            menus = [bank if x in freed else rankings[x][:cut] for x, bank in enumerate(banks)]
            expected = literal(case, menus)
            actual = sat(case, root, rankings, freed, cut)
            assert actual == expected and tuple(map(tuple, planted)) in actual, (n, k, cut)
            rows.append(dict(cut=cut, tuples=prod(map(len, menus)),
                             distinct_move_tuples=len(actual)))
        # A contradictory reset is a negative control for both formula arms.
        bad_name = {readers[0]: (case.ciphertext[0][0] + 1) % n}
        no_fit = LayoutCase(n, a, bad_name, case.moves, case.ciphertext, text, "-", "-", readers)
        assert all(not sat(no_fit, toy_root(no_fit), rankings, freed, cut) for cut in (1, 2))
        results.append(dict(cards=n, freed=freed, menu_sizes=[len(banks[x]) for x in freed],
                            reset_names_supplied=0, comparisons=rows, contradictory_reset=True))
    write(output, dict(status="PASS", cases=results, seconds=awake() - started))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
