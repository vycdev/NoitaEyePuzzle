"""Finite occurrence tests and planted assumptions on the 1786 controls."""

from itertools import product
from random import Random
from time import process_time

from cg1426_pool import MeteredFormula
from cs1464_engine import legal_rows
from ft1578_runtime import write
from pysat.solvers import Cadical300
from sd1786_checks import trial
from sd1786_rule import certify, shape

from aq1793_reader import AnonymousPool, endpoints, intersection, pull, rare_letters, row_count


def simulate(n, readers, q, lines, rows):
    """Independent per-occurrence deck walk for the tiny controls."""
    result = []
    for text, moves in zip(lines, rows, strict=True):
        deck = q[:]
        glyphs = []
        for x, row in zip(text, moves, strict=True):
            glyphs.append(deck[readers[x]])
            deck = [deck[(value + 1) % n] for value in row]
        result.append(glyphs)
    return result


def tiny():
    rng = Random(1793000)
    checks = dict(transport=0, possible=0, impossible=0, assignments=0, intersection=0)
    for n in (4, 5, 6):
        menu = list(legal_rows(n))
        identity = menu[0]
        for row in menu:
            assert [((x - 1) % n) for x in pull(n, endpoints(row))] == row
        for _ in range(35):
            desired = rng.choice(menu)
            masks = {x: desired[x] if rng.random() < .85 else rng.randrange(n)
                     for x in rng.sample(range(n), rng.randrange(n + 1))}
            assert row_count(n, masks) == sum(all(row[x] == y for x, y in masks.items()) for row in menu)
            checks["intersection"] += 1
        q = rng.sample(range(n), n)
        readers = [0, n // 2]
        for cribs in ([[1, None, 1]], [[None, 1, None]], [[1, 0], [1, 1]],
                      [[1, 0], [1, 0]], [[0, None, 1, 0]]):
            # Enumerate all hidden letters and legal local rows. Final moves
            # are unobserved and can always be extended by identity.
            options = [[(x, row) for x in ([known] if known is not None else [0, 1])
                        for row in (menu if x == 1 and i + 1 < len(line) else [identity])]
                       for line in cribs for i, known in enumerate(line)]
            outcomes = set()
            for configuration in product(*options):
                text, moves, i = [], [], 0
                for crib in cribs:
                    xs, rs = zip(*configuration[i:i + len(crib)], strict=True)
                    text.append(xs)
                    moves.append(rs)
                    i += len(crib)
                result = simulate(n, readers, q, text, moves)
                outcomes.add(tuple(map(tuple, result)))
                checks["assignments"] += 1
            # Exhaust all observed ciphertext combinations on n<=5. For
            # n=6 only the independently drawn positives/negatives are used.
            universe = list(product(range(n), repeat=sum(map(len, cribs))))
            cases = universe if n <= 5 else rng.sample(universe, 80)
            for flat in cases:
                glyphs, i = [], 0
                for crib in cribs:
                    glyphs.append(list(flat[i:i + len(crib)]))
                    i += len(crib)
                expected = tuple(map(tuple, glyphs)) in outcomes
                packet = dict(n=n, a=2, sites=readers, names=list(enumerate(q)), moves=[[0, identity]],
                              crib=cribs, ciphertext=glyphs)
                key = dict(q=q, T=[identity, identity])
                with Cadical300() as solver:
                    pool = AnonymousPool(MeteredFormula(solver), packet, [[identity], [identity]], key, (1,))
                    pool.build(packet)
                    assert solver.solve() == expected, (n, cribs, glyphs)
                checks["possible" if expected else "impossible"] += 1
                checks["transport"] += 1
    return checks


def controls(output, threshold):
    tests = tiny()
    results = []
    for i in range(40):
        started = process_time()
        seed = 17860000 + i
        packet, key = trial(seed, i >= 30)
        rare = rare_letters(packet, threshold)
        assert all(shape(row, x, packet["n"]) for x, row in enumerate(key["T"]))
        with Cadical300() as solver:
            # Exactly the planted bank is supplied for common letters here.
            # Checking menu inclusion is a separate, proposal-dependent test.
            formula = MeteredFormula(solver)
            pool = AnonymousPool(formula, packet, [[row] for row in key["T"]], key, rare)
            pool.build(packet)
            planted = pool.assumptions(key)
            occurrences = pool.occurrences(key)
            asserted = pool.occurrence_assumptions(occurrences)
            assert -1 not in planted + asserted and solver.solve(assumptions=planted + asserted)
            q, common, text = pool.candidate(set(solver.get_model()))
            assert q == key["q"] and text == key["plaintext"]
            assert all(intersection(packet, q, common, text, rare).values())
            if i in {0, 30}:
                pool.rebuild_constraints()
                assert solver.solve(assumptions=[*planted, *asserted, pool.rebuild_gate])
                rebuilt = pool.model_key(q, common, text, set(solver.get_model()))
                assert certify(packet, rebuilt, "sound")["letters"] == 1027
        results.append(dict(seed=seed, shifted=i >= 30, rare=list(rare), occurrences=len(occurrences),
                            cpu_seconds=process_time() - started, planted_sat=True))
        if (i + 1) % 5 == 0:
            print("Planted SAT controls", i + 1, flush=True)
        write(output, dict(status="RUNNING", tiny=tests, controls=results))
    fresh_packet, fresh_key = trial(17930001, False, double=True)
    replay = certify(fresh_packet, fresh_key, "sound")
    assert replay["letters"] == 1027 and replay["messages"] == 9
    write(output, dict(status="PASS", tiny=tests, controls=results,
                       fresh_roundtrip=replay, fresh_roundtrip_seed=17930001,
                       exact_rebuild_controls=2))
