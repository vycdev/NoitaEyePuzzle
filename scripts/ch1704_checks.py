"""Compare minimal row diagnoses with the literal finite puzzle."""

from contextlib import ExitStack
from itertools import combinations
from math import prod
from pathlib import Path
from random import Random
import signal
import sys

from ch1704_native import NativeRoot
from ch1704_solver import Puzzle, diagnose, minimum_hit
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt
from ft1578_runtime import awake, write
from rr1702_checks import literal
from rr1702_solver import timed_out
from wt1694_checks import literal_moves


def audit(destination):
    signal.signal(signal.SIGALRM, timed_out)
    rng = Random(1704000)
    results = []
    for n, a, bound, errors in ((7, 4, 2, 2), (9, 3, 1, 2), (11, 3, 2, 1)):
        readers = [n * x // a for x in range(a)]
        banks = [list(literal_moves(n, x, readers)) for x in range(a)]
        planted = [rng.choice(rows) for rows in banks]
        q = rng.sample(range(n), n)
        text = [[*range(a), *[rng.randrange(a) for _ in range(10)]] for _ in range(3)]
        case = LayoutCase(n, a, {}, {0: planted[0]}, encrypt(text, q, planted, readers),
                          text, "-", "-", readers)
        first = planted.copy()
        damaged = rng.sample(range(1, a), errors)
        for x in damaged:
            first[x] = next(row for row in banks[x] if row != planted[x])
        guess = dict(T=first, q=rng.sample(range(n), n))
        margins = {x: (x + n) % 3 for x in range(a)}
        root = toy_root(case)
        fitting = {}
        for k in range(a):
            for subset in combinations(range(1, a), k):
                opened = frozenset(subset)
                menus = [bank if x in opened else [first[x]] for x, bank in enumerate(banks)]
                fitting[opened] = literal(case, menus)
        feasible = {released: bool(keys) for released, keys in fitting.items()}
        # The audit compares every subset in scope, and also the native core
        # semantics when called with different combinations of row assumptions.
        expected = {x for x, yes in feasible.items()
                    if len(x) <= bound and yes and not any(feasible[y] for y in feasible if y < x)}
        events = []
        accepted_moves = 0
        end = awake() + 180
        with ExitStack() as stack:
            puzzle = Puzzle(stack, case, root, guess, end, NativeRoot(destination.with_suffix('.native')))
            puzzle.build_shared()
            for released, answer in feasible.items():
                active = puzzle.all_rows - released
                propagated = puzzle.propagate(active, end)
                assert propagated is not None
                if propagated["root_consistent"]:
                    masks = propagated["root_domains"]
                    for rows in fitting[released]:
                        assert all(masks[x * n + new] & (1 << ((old + 1) % n))
                                   for x, row in enumerate(rows) for new, old in enumerate(row))
                    accepted_moves += len(fitting[released])
                else:
                    assert not answer
                verdict, _, core = puzzle.gated(active, end, extract=False)
                assert verdict == ("SAT" if answer else "UNSAT"), (n, released, verdict, answer)
                if core is not None:
                    assert core <= active
                    checked, _, _ = puzzle.gated(core, end, extract=False)
                    assert checked == "UNSAT"
            # Verify the selector's tie behavior exhaustively against the literal
            # row-subset order for the core sequence actually seen in this audit.
            status, lower, found, pending = diagnose(
                puzzle, margins, bound, end, lambda row, _key: events.append(row), enumerate_all=True
            )
            assert status == "EXHAUSTED" and not pending and set(found) == expected, (n, found, expected)
            cores, covered = [], []
            for entry in events:
                hits = [x for x in feasible if all(x & core for core in cores)
                        and not any(d <= x for d in covered)]
                selected = min(hits, key=lambda x: (len(x), sum(margins[y] for y in x), sorted(x)))
                assert sorted(selected) == entry["freed"]
                assert minimum_hit(puzzle.rows, cores, margins, covered=covered) == selected
                if entry["status"] == "UNSAT":
                    core = frozenset(entry["core"])
                    assert not feasible[puzzle.all_rows - core]
                    cores.append(core)
                else:
                    covered.append(frozenset(entry["freed"]))
        results.append(dict(cards=n, bound=bound, subsets=len(feasible), compared=sum(
            len(x) <= bound for x in feasible), literal_move_tuples=sum(
            prod(len(banks[x]) for x in freed) for freed in feasible), discharged_cores=len(cores), lower_bound=lower,
            diagnoses=sorted(map(sorted, found)), literal_witnesses_retained_by_native=accepted_moves))
    assert sum(len(row["diagnoses"]) for row in results) >= 2
    write(destination, dict(status="PASS", cases=results))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
