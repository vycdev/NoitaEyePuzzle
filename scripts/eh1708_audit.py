"""Enumerate complete keys independently on three tiny puzzle packets."""
from contextlib import ExitStack
from itertools import combinations, permutations
from math import prod
from pathlib import Path
from random import Random
import signal
import sys

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt
from eh1708_inputs import native
from eh1708_solver import BoundedFormula, RowPuzzle, bits, certify, decide, row_mask, route_cores, select
from ft1578_runtime import awake, write
from rr1702_checks import literal
from rr1702_solver import timed_out, variant
from wt1694_checks import literal_moves
from wt1694_solver import solver_for, stock


def key_signature(key):
    return tuple(key["q"]), tuple(map(tuple, key["T"]))


def literal_resets(case, rows):
    """Read observed names on the initially numbered deck, then fill unused names."""
    known = {}
    for text, symbols in zip(case.crib, case.ciphertext, strict=True):
        deck = list(range(case.n))
        for x, glyph in zip(text, symbols, strict=True):
            slot = deck[case.readers[x]]
            assert known.setdefault(slot, glyph) == glyph
            deck = [deck[(v+1) % case.n] for v in rows[x]]
    unused = [x for x in range(case.n) if x not in known.values()]
    slots = [x for x in range(case.n) if x not in known]
    for rest in permutations(unused):
        names = known | dict(zip(slots, rest, strict=True))
        yield tuple(names[x] for x in range(case.n)), rows


def collect(solver, pool, puzzle, released, assumptions=()):
    result = set()
    released = tuple(released)
    if pool.names is None:
        return result
    while solver.solve(assumptions=list(assumptions)):
        key, _ = stock.extract(pool, solver, "eager")
        certify(puzzle, key, released)
        sig = key_signature(key)
        assert sig not in result
        result.add(sig)
        pool.formula.add(*(-literal for literal in stock.assumptions(pool, key)))
    return result


def audit(dest):
    signal.signal(signal.SIGALRM, timed_out)
    rng = Random(1708000)
    summary = []
    for n, a, mistakes, length in ((7, 4, 2, 10), (9, 3, 2, 14), (11, 3, 1, 16)):
        readers = [n*x//a for x in range(a)]
        banks = [list(literal_moves(n, x, readers)) for x in range(a)]
        planted = [rng.choice(bank) for bank in banks]
        q = rng.sample(range(n), n)
        text = [[*range(a), *[rng.randrange(a) for _ in range(length)]] for _ in range(3)]
        case = LayoutCase(n, a, {}, {0: planted[0]}, encrypt(text, q, planted, readers),
                          text, "-", "-", readers)
        first = planted.copy()
        for x in rng.sample(range(1, a), mistakes):
            first[x] = next(row for row in banks[x] if row != planted[x])
        root = toy_root(case)
        guess = dict(T=first, q=rng.sample(range(n), n))
        margins = {x: (x+n) % 3 for x in range(a)}
        subsets = {}
        tuple_count = 0
        for k in range(a):
            for subset in combinations(range(1, a), k):
                mask = row_mask(subset)
                menus = [bank if x in subset else [first[x]] for x, bank in enumerate(banks)]
                tuple_count += prod(map(len, menus))
                subsets[mask] = {key for rows in literal(case, menus) for key in literal_resets(case, rows)}
        assert key_signature(dict(T=planted, q=q)) in subsets[(1 << a)-2]
        end = awake()+180
        receipt = []
        with ExitStack() as parent:
            puzzle = RowPuzzle(parent, case, root, guess, end, native(dest.with_suffix(".native")))
            assert puzzle.releasable == tuple(range(1, a))
            cores = route_cores(case, root, puzzle.pulled)
            assert all(not keys or all(mask & core for core in cores) for mask, keys in subsets.items())
            for k in range(7):
                expected = set.union(*(keys for mask, keys in subsets.items() if mask.bit_count() <= k))
                tried, a_keys = set(), set()
                while True:
                    verdict, released = select(puzzle.releasable, cores, margins, tried, k, awake()+2)
                    remaining = [mask for mask in subsets if mask not in tried
                                 and mask.bit_count() <= k and all(mask & c for c in cores)]
                    if not remaining:
                        assert verdict == "EMPTY"
                        break
                    wanted = min(remaining, key=lambda mask: (mask.bit_count(),
                                 sum(margins[x] for x in bits(mask)), tuple(bits(mask))))
                    assert verdict == "HIT" and released == wanted
                    tried.add(released)
                    narrowed, _ = puzzle.narrow(puzzle.all_rows - set(bits(released)))
                    with solver_for(variant(case)) as solver:
                        if narrowed is None:
                            keys = set()
                        else:
                            pool = stock.build(solver, case, narrowed, variant(case))
                            keys = collect(solver, pool, puzzle, bits(released))
                        assert keys == subsets[released]
                        a_keys.update(keys)
                with ExitStack() as stack:
                    b = BoundedFormula(stack, puzzle, cores, 6, fixed_transport=True)
                    b_keys = collect(b.solver, b.pool, puzzle, puzzle.releasable, b.assumptions(k))
                    assert all(sum(row != tuple(guess["T"][x]) for x, row in enumerate(rows)) <= k
                               for _, rows in b_keys)
                assert a_keys == b_keys == expected, (n, k, len(a_keys), len(b_keys), len(expected))
                receipt.append(dict(k=k, exact_keys=len(expected), subsets_considered=len(tried)))
            decision_cores = {}
            for core_order in ("smoother", "diverse"):
                events = []
                config = dict(schedule=[("A", 90), ("B", 150)], repair_seconds=8,
                              build_seconds=15, size_bound=min(6, a-1), core_order=core_order)
                answer = decide(puzzle, margins, config, events.append)
                assert answer["status"] == "CERTIFIED" and key_signature(answer["certificate"]) in expected
                seed_masks = [row_mask(c) for c in events[0]["cores"]]
                assert all(all(mask & c for c in seed_masks) for mask, keys in subsets.items() if keys)
                assert all(all(mask & row_mask(event["core"]) for mask, keys in subsets.items() if keys)
                           for event in events if "core" in event)
                decision_cores[core_order] = answer["known_cores"]
        summary.append(dict(cards=n, subsets=len(subsets), tuples=tuple_count, k=receipt,
                            seed_cores=len(cores), decision_cores=decision_cores, verdict="PASS"))
    write(dest, dict(status="PASS", cases=summary))


if __name__ == "__main__":
    audit(Path(sys.argv[1]))
