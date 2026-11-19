"""Finite W4 oracles, opened-row controls, and load-geometry probe."""
from collections import Counter
from dataclasses import replace
from itertools import combinations, permutations, product
import os
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cg1426_pool import MeteredFormula, peak_rss
from cl1466_checks import toy_root
from cl1466_engine import LayoutCase, load_case
from cn1420_run import resident
from nm1399_run import encrypt
from sc1409_replay_io import read, text_hash, write
from sc1409_replay_sat import TRUE, Permutation, awake
from sc1409_sat import SEED
from w4c1471_engine import W4Pool, canonical_swaps, support_bound
from w4c1471_grade import w4_physical


def apply_swaps(n, swaps):
    row = list(range(n))
    for a, b in swaps:
        row[a], row[b] = row[b], row[a]
    return tuple(row)


def factor_rows(n):
    """Exhaust the canonical factors on each possible active vertex set."""
    yield tuple(range(n)), []
    for support in range(2, 5):
        for sites in combinations(range(n), support):
            for depth in range(1, support):
                for ends in combinations(sites[1:], depth):
                    for starts in product(*[tuple(x for x in sites if x < b) for b in ends]):
                        if set(starts).union(ends) == set(sites):
                            factors = list(zip(starts, ends, strict=True))
                            yield apply_swaps(n, factors), factors


def legal_catalogue(n):
    # Independent definition using all permutations for the seven-card oracle.
    return {row for row in permutations(range(n)) if sum(i != j for i, j in enumerate(row)) <= 4}


def catalogue(path, output):
    counts = {}
    for n in (7, 29):
        observed, shapes = set(), Counter()
        for row, swaps in factor_rows(n):
            assert len(swaps) <= 3 and row not in observed
            assert canonical_swaps(row) == swaps + [(0, 0)] * (3 - len(swaps))
            shapes[sum(i != j for i, j in enumerate(row))] += 1
            observed.add(row)
        if n == 7:
            assert observed == legal_catalogue(n) == sat_rows(n)
            assert len(observed) == 407
        else:
            with Path(path).open() as stream:
                for line in stream:
                    observed.remove(tuple(map(int, line.split())))
            assert not observed and sum(shapes.values()) == 221474
        counts[str(n)] = dict(shapes, total=sum(shapes.values()))
    write(output, dict(status="PASS", counts=counts, seven_card_sat_sets_equal=True,
                        twenty_nine_card_factorization_matches_pinned_catalogue=True,
                        unique_factors=True))


def sat_rows(n):
    """Enumerate actual SAT factors by blocking endpoint assignments."""
    with Cadical300() as solver:
        formula = MeteredFormula(solver)
        move = Permutation(formula, [(1 << n) - 1] * n)
        move.moved = support_bound(formula, move, n)
        pool = object.__new__(W4Pool)
        pool.n, pool.formula = n, formula
        endpoints = pool.factor_unknown(move)
        found = set()
        while solver.solve():
            values = set(solver.get_model())
            row = tuple((p - 1) % n for p in move.selected(values, inverse=True))
            assert row not in found, "nonunique SAT factorization"
            found.add(row)
            assigned = [(i, lit) for endpoint in endpoints for i, lit in endpoint.guards.items()
                        if lit in values]
            assert [i for i, _ in assigned] == [i for pair in canonical_swaps(row) for i in pair]
            solver.add_clause([-lit for _, lit in assigned])
    return found


def bank(n, readers, letter, catalogue):
    return [row for row in sorted(catalogue)
            if all((row[r] + 1) % n != readers[letter] for r in readers)]


def brute(case, banks):
    """Enumerate complete keys and trace the reads without solver internals."""
    n, readers = case.n, case.readers
    lookup = {r: x for x, r in enumerate(readers)}
    free_slots = [i for i in range(n) if i not in case.names]
    free_glyphs = [i for i in range(n) if i not in case.names.values()]
    names = []
    for values in permutations(free_glyphs):
        q = [case.names.get(i, -1) for i in range(n)]
        for slot, glyph in zip(free_slots, values, strict=True):
            q[slot] = glyph
        names.append(tuple(q))
    rows = [[tuple(case.moves[x])] if x in case.moves else banks[x] for x in range(case.a)]
    result = {}
    for keyrows in product(*rows):
        pulls = [tuple((old + 1) % n for old in row) for row in keyrows]
        for q in names:
            texts = []
            for cipher, crib in zip(case.ciphertext, case.crib, strict=True):
                deck = q
                text = []
                for glyph, known in zip(cipher, crib, strict=True):
                    letter = lookup.get(deck.index(glyph))
                    if letter is None or (known is not None and letter != known):
                        break
                    text.append(letter)
                    deck = tuple(deck[i] for i in pulls[letter])
                else:
                    texts.append(tuple(text))
                    continue
                break
            else:
                result[q, keyrows] = tuple(texts)
    trials = len(names)
    for choices in rows:
        trials *= len(choices)
    return result, trials


def key_id(key):
    return tuple(key["q"]), tuple(map(tuple, key["T"]))


def toys(seed, count, output):
    rng = Random(seed)
    n, rows = 7, legal_catalogue(7)
    checks, witnesses = [], set()
    for trial in range(count):
        a = 3
        readers = [0, *sorted(rng.sample(range(1, n - 1), a - 1))]
        banks = [bank(n, readers, x, rows) for x in range(a)]
        q = rng.sample(range(n), n)
        planted = [list(range(n)), *(list(rng.choice(banks[x])) for x in range(1, a))]
        sizes = [rng.randrange(7, 14) for _ in range(trial % 2 + 1)]
        messages = [[rng.randrange(a) for _ in range(size)] for size in sizes]
        both_unknown = trial % 6 == 0
        given = {0: planted[0]} if both_unknown else {0: planted[0], 2: planted[2]}
        names = dict(enumerate(q if both_unknown else q[:3]))
        case = LayoutCase(n, a, names, given, [], [], "", "", readers)
        case.ciphertext = encrypt(case.packet(), q, planted, messages)
        case.crib = [[x if i in {0, 1, len(body) // 2} else None for i, x in enumerate(body)]
                     for body in messages]
        expected, trials = brute(case, banks)
        assert key_id(dict(q=q, T=planted)) in expected
        with Cadical300() as solver:
            formula = MeteredFormula(solver)
            pool = W4Pool(formula, case, toy_root(case))
            pool.prepare("A")
            actual = {}
            while solver.solve():
                values = set(solver.get_model())
                key, pushes = pool.candidate(values)
                text, failures = pool.trace(key, pushes, values)
                assert not failures
                w4_physical(case.packet(), key, text, case.names, case.moves)
                signature = key_id(key)
                assert signature not in actual
                actual[signature] = tuple(map(tuple, text))
                pool.block(key, pushes)
        assert actual == expected, trial
        witnesses.update(sum(i != j for i, j in enumerate(r))
                         for (_, key_rows) in actual for r in key_rows)
        checks.append(dict(trial=trial, readers=readers, keys=len(actual), trials=trials,
                           texts=len(set(actual.values())), both_rows_unknown=both_unknown))
    assert witnesses == {0, 2, 3, 4}
    write(output, dict(status="PASS", cases=checks, shapes=sorted(witnesses)))


def profile(packet, root_path, output):
    case = load_case(packet)
    start = awake()
    with Cadical300() as solver:
        solver.configure({"seed": SEED})
        formula = MeteredFormula(solver)
        model = W4Pool(formula, case, read(root_path))
        model.prepare("B")
        write(output, dict(status="PASS", known=sum(x is not None for line in case.crib for x in line),
                           rss_bytes=resident(os.getpid()), peak_rss_bytes=peak_rss(),
                           seconds=awake() - start, counts=formula.counts(),
                           families=formula.family_counts(), topology=dict(model.topology)))


def prefix_name_conflict(case, rows):
    """Check whether fixed moves and known reads force incompatible names."""
    n = case.n
    pulled = [[(i + 1) % n for i in row] for row in rows]
    forward, inverse = {}, {}
    for cipher, crib in zip(case.ciphertext, case.crib, strict=True):
        deck = list(range(n))
        for glyph, x in zip(cipher, crib, strict=True):
            if x is None:
                break
            slot = deck[case.readers[x]]
            if forward.setdefault(slot, glyph) != glyph or inverse.setdefault(glyph, slot) != slot:
                return True
            deck = [deck[i] for i in pulled[x]]
    return False


def row_controls(packet, answer, rows_path, output):
    case, truth = load_case(packet), read(answer)
    n = case.n
    true = truth["T"]
    assert not prefix_name_conflict(case, true)
    # Choose the first different legal row that provably conflicts with
    # known emissions, with the other rows fixed and card names free.
    letter = next(x for line in case.crib for x in line if x not in (0, None))
    wrong = None
    with Path(rows_path).open() as stream:
        for line in stream:
            row = list(map(int, line.split()))
            if row == true[letter] or any((row[r] + 1) % n == case.readers[letter] for r in case.readers):
                continue
            proposed = true.copy()
            proposed[letter] = row
            if prefix_name_conflict(case, proposed):
                wrong = proposed
                break
    assert wrong is not None
    checked = []
    for rows, expected_sat in ((true, True), (wrong, False)):
        pinned = replace(case, moves=dict(enumerate(rows)))
        with Cadical300() as solver:
            formula = MeteredFormula(solver)
            pool = W4Pool(formula, pinned, toy_root(pinned))
            pool.prepare("A")
            satisfiable = solver.solve()
            assert satisfiable == expected_sat
            record = dict(status="SAT" if satisfiable else "UNSAT", counts=formula.counts())
            if satisfiable:
                values = set(solver.get_model())
                key, pushes = pool.candidate(values)
                text, fails = pool.trace(key, pushes, values)
                assert not fails and text == truth["plaintext"] and key["T"] == true
                w4_physical(pinned.packet(), key, text, pinned.names, pinned.moves)
                record.update(characters=sum(map(len, text)), messages=len(text), text_sha256=text_hash(text))
            checked.append(record)
    write(output, dict(status="PASS", true=checked[0], wrong=checked[1], wrong_letter=letter,
                       wrong_legal_row=wrong[letter], names_supplied=False))


if __name__ == "__main__":
    mode, *args = sys.argv[1:]
    if mode == "toys":
        toys(int(args[0]), int(args[1]), *args[2:])
    else:
        {"catalogue": catalogue, "profile": profile, "controls": row_controls}[mode](*args)
