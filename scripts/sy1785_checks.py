"""Exhaustive small-deck checks and fresh supplied-key practice controls."""

from hashlib import sha256
from itertools import combinations, permutations
from random import Random
from time import process_time

from ft1578_runtime import write


def brute_rows(n, readers, letter, masks):
    slots = tuple(range(n))
    for size in (0, 3, 4) if letter else (0,):
        for support in combinations(slots, size):
            for images in permutations(support):
                row = list(slots)
                for dest, old in zip(support, images, strict=True):
                    row[dest] = old
                if any(row[i] == i for i in support):
                    continue
                if size == 4 and any(row[row[i]] != i for i in support):
                    continue
                if any((row[i] + 1) % n == readers[letter] for i in readers):
                    continue
                if all(mask >> ((old + 1) % n) & 1 for mask, old in zip(masks, row, strict=True)):
                    yield tuple(row)


def tiny(shifted=False):
    from cg1426_pool import MeteredFormula
    from dc1483_lean import CompactTransport
    from pysat.solvers import Cadical300
    from sc1409_replay_sat import TRUE
    from sy1785_symbolic import move_arcs, symbolic_factor

    rng = Random(178501)
    checks = []
    for n in range(7, 14):
        layouts = ((3, 1), (4, 3)) if shifted else ((3, 0), (3, 1), (4, 2), (4, 3))
        for a, letter in layouts:
            readers = [n*x//a for x in range(a)]
            if shifted:
                index, shift = (1, -1) if a == 3 else (2, 1)
                readers[index] += shift
                assert sorted(set(readers)) == readers and n - 1 not in readers
            masks = [(1 << n) - 1] * n
            if letter == 3:
                masks = [mask & ~(1 << rng.randrange(n)) for mask in masks]
            expected = set(brute_rows(n, readers, letter, masks))
            actual = set()
            with Cadical300() as solver:
                pool = object.__new__(CompactTransport)
                pool.formula, pool.n = MeteredFormula(solver), n
                move = move_arcs(pool.formula, n, masks, letter, readers)
                symbolic_factor(pool, move)
                while solver.solve():
                    selected = move.selected(set(solver.get_model()), inverse=True)
                    row = tuple((old - 1) % n for old in selected)
                    assert row not in actual and row in expected, (n, a, letter, row)
                    actual.add(row)
                    block = [move.inverse[i][old] for i, old in enumerate(selected)]
                    solver.add_clause([-lit for lit in block if lit != TRUE])
            assert actual == expected, (n, a, letter, len(actual), len(expected))
            checks.append(dict(cards=n, readers=readers, letter=letter, arc_masks=letter == 3,
                               legal_rows=len(actual)))
    return checks


def roundtrips():
    from cg1426_pool import MeteredFormula
    from cl1466_checks import toy_root
    from cl1466_engine import LayoutCase
    from ds1484_packets import encrypt
    from nj1606_common import LENGTHS, replay
    from pysat.solvers import Cadical300
    from rr1702_inputs import generate_key
    from sy1785_symbolic import SymbolicPool, add_menus, constrain_menus
    from wt1694_solver import stock

    cards, a = 83, 27
    sites = [cards*x//a for x in range(a)]
    results = []
    for seed, free in ((178502, {1, 8}), (178503, {3, 14, 22})):
        rng = Random(seed)
        key = generate_key(cards, sites, seed + 100)
        text = [[rng.randrange(a) for _ in range(size)] for size in LENGTHS]
        key["plaintext"] = text
        cipher = encrypt(text, key["q"], key["T"], sites)
        crib = [row[:14] + [None] * (len(row) - 14) for row in text]
        case = LayoutCase(cards, a, {}, {0: key["T"][0]}, cipher, crib, "-", "-", sites)
        packet = vars(case) | {"moves": list(case.moves.items()), "names": []}
        physical = replay(packet, key, "L1249")
        menus = [[row] if x not in free else [list(range(cards))] for x, row in enumerate(key["T"])]
        root, admitted = constrain_menus(case, toy_root(case), menus, free, False)
        with Cadical300() as solver:
            pool = SymbolicPool(MeteredFormula(solver), case, root, free)
            add_menus(pool, admitted)
            pool.prepare("B")
            for path in pool.paths:
                pool.extend(path, 19)
            given = stock.assumptions(pool, key)
            assert -1 not in given and solver.solve(assumptions=given)
            values = set(solver.get_model())
            found, pushes = pool.candidate(values)
            result, failures = pool.trace(found, pushes, values)
            assert not failures and result == text and found == {"q": key["q"], "T": key["T"]}
            assert replay(packet, found | {"plaintext": result}, "L1249") == physical
            results.append(dict(seed=seed, free=sorted(free), encoded_hidden_reads=45, **physical,
                                key_sha256=sha256(repr(key).encode()).hexdigest()))
    return results


def run(output):
    started = process_time()
    small = tiny()
    print("Small decks", len(small), "rows", sum(row["legal_rows"] for row in small), flush=True)
    write(output, dict(status="PASS", tiny=small, known=roundtrips(),
                       cpu_seconds=round(process_time() - started, 6)))


def layout_audit(output):
    started = process_time()
    rows = tiny(shifted=True)
    write(output, dict(status="PASS", tiny=rows,
                       cpu_seconds=round(process_time() - started, 6)))
