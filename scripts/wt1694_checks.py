"""Literal-key and corpus-free checks for the whole-text practice engine."""
from dataclasses import replace
from itertools import combinations, permutations
from random import Random

import numpy as np

from cl1466_checks import toy_root
from cl1466_engine import LayoutCase
from ds1484_packets import encrypt, legal_row
from ft1578_runtime import awake
from sc1409_replay_sat import FALSE
from wt1694_solver import (Cuts, LEVELS, NativeRanking, pinned_rows, relax_core,
                           solver_for, stock)


def literal_moves(n, letter, readers):
    identity = list(range(n))
    for size in (0, 3, 4) if letter else (0,):
        for changed in combinations(range(n), size):
            for images in permutations(changed):
                if any(x == y for x, y in zip(changed, images, strict=True)):
                    continue
                row = identity.copy()
                for site, image in zip(changed, images, strict=True):
                    row[site] = image
                if legal_row(row, letter, readers, n):
                    yield row


def exact_key(case, root, truth, variant, expected):
    n, a = case.n, case.a
    native = NativeRanking()
    probabilities = np.ones((a, n, n))
    ranks, menu_counts = native.rows(case, probabilities)
    assert len(stock.replay(case.packet(), truth)) == 1027
    before = awake()
    with solver_for(variant) as solver:
        pool = stock.build(solver, case, root, variant)
        base = pool.formula.counts()
        assert base == expected, (base, expected)
        assert "copy_ties" not in pool.formula.family_counts()
        cuts = Cuts.build(pool, ranks, pinned_rows(case))
        given = stock.assumptions(pool, truth)
        assert FALSE not in given and solver.solve(assumptions=given)
        witness, _ = stock.extract(pool, solver, "eager")
        assert witness == truth
        # Prefer a physical mismatch with all changed arcs present so that the
        # rejection exercises the transport clauses as well as the arc domain.
        mutation = None
        for letter in pinned_rows(case):
            for alternative in ranks[letter]:
                if alternative == truth["T"][letter]:
                    continue
                changed = truth["T"].copy()
                changed[letter] = alternative
                bad_key = dict(q=truth["q"], T=changed)
                assumptions = stock.assumptions(pool, bad_key)
                if FALSE in assumptions:
                    continue
                altered = encrypt(truth["plaintext"], truth["q"], changed, case.readers)
                if altered != case.ciphertext:
                    mutation = dict(letter=letter, changed_messages=sum(
                        left != right for left, right in zip(altered, case.ciphertext, strict=True)))
                    assert legal_row(alternative, letter, case.readers, n)
                    assert not solver.solve(assumptions=assumptions)
                    break
            if mutation:
                break
        assert mutation is not None
        return dict(status="PASS", exact_messages=9, letters=1027, base_cnf=base,
                    guarded_cnf=pool.formula.counts(), menu_counts=menu_counts,
                    wrong_row=mutation, variable_rows=len(cuts.levels),
                    awake_seconds=awake() - before, peak_rss_bytes=stock.peak_rss())


def signature(key):
    return tuple(key["q"]), tuple(key["T"][1])


def enumerate_sat(pool, solver, assumptions):
    found = set()
    # Scope each projection block to this enumeration so later cut levels
    # see every key again in the same incremental solver.
    gate = pool.formula.fresh()
    while solver.solve(assumptions=[gate, *assumptions]):
        key, _ = stock.extract(pool, solver, "eager")
        identifier = signature(key)
        assert identifier not in found
        found.add(identifier)
        pool.formula.add(-gate, *(-lit for lit in stock.assumptions(pool, key)))
    return found


def toys():
    rng = Random(1694002)
    native = NativeRanking()
    rows = []
    for index, n in enumerate((7, 8, 9, 9, 10, 11, 11, 7)):
        a = 3
        readers = [n * k // a for k in range(a)]
        bank = list(literal_moves(n, 1, readers))
        probs = np.random.default_rng(1694002 + index).lognormal(size=(a, n, n))
        # The archived score sums the diagonal first, then the deltas of
        # changed entries in ascending site order.
        logs = np.log(probs[1])
        base = sum(logs[i, i] for i in range(n))
        def score(row):
            value = base
            for site, glyph in enumerate(row):
                if site != glyph:
                    value += logs[site, glyph] - logs[site, site]
            return value
        ordered = sorted(bank, key=score, reverse=True)
        q = rng.sample(range(n), n)
        target = ordered[min(len(ordered) - 1, (0, 1, 5, 20, 90, 129, 129, 129)[index])]
        moves = [list(range(n)), target, list(range(n))]
        text = [[0, 1, 2, 1, 0, 1, 1, 2], [2, 1, 0, 1, 2, 0, 1]]
        cipher = encrypt(text, q, moves, readers)
        open_names = set(rng.sample(range(n), 3))
        fixed_q = {slot: glyph for slot, glyph in enumerate(q) if slot not in open_names}
        case = LayoutCase(n, a, fixed_q, {0: moves[0], 2: moves[2]}, cipher, text, "-", "-", readers)
        ranked, counts = native.rows(case, probs)
        shuffled, other_counts = native.rows(case, probs, mode=1)
        true_rank, _ = native.rows(case, probs, mode=2, target=moves)
        assert counts == other_counts and counts[1] == len(bank)
        assert ranked[1] == ordered[:128] and true_rank[1] == ordered.index(target) + 1
        assert len({tuple(row) for row in shuffled[1]}) == min(128, len(bank))
        assert all(row in bank for row in shuffled[1])

        exact = set()
        open_slots = sorted(open_names)
        for glyphs in permutations(q[slot] for slot in open_slots):
            trial = q.copy()
            for slot, glyph in zip(open_slots, glyphs, strict=True):
                trial[slot] = glyph
            for row in bank:
                if encrypt(text, trial, [moves[0], row, moves[2]], readers) == cipher:
                    exact.add((tuple(trial), tuple(row)))
        variant = "stock" if index % 2 == 0 else "compact"
        truth = dict(q=q, T=moves, plaintext=text)
        with solver_for(variant) as solver:
            pool = stock.build(solver, case, toy_root(case), variant)
            gates = Cuts.build(pool, ranked, [1])
            comparisons = []
            for m in (*LEVELS, 1):
                active = ([gates.pins[1]] if m == 1 else list(gates.assumptions({1: m}, ())))
                expected = (exact if m is None else
                            {item for item in exact if list(item[1]) in ordered[:m]})
                actual = enumerate_sat(pool, solver, active)
                assert actual == expected
                comparisons.append(dict(m=m, keys=len(actual)))
            cutoffs, pins = {1: LEVELS[0]}, {1}
            release = []
            while True:
                active = gates.assumptions(cutoffs, pins)
                if solver.solve(assumptions=[*stock.assumptions(pool, truth), *active]):
                    recovered, _ = stock.extract(pool, solver, "eager")
                    assert recovered == truth
                    break
                core = [lit for lit in solver.get_core() if lit in active]
                assert core
                release.append(relax_core(core, active, cutoffs, pins))
            assert any(row["pins_dropped"] == [1] for row in release) == (true_rank[1] > 1)
            assert (cutoffs[1] is None) == (true_rank[1] > 128)
            rows.append(dict(cards=n, variant=variant, literal_keys=6 * len(bank),
                             true_rank=true_rank[1], comparisons=comparisons, release=release))
    return dict(status="PASS", cases=rows, case_count=len(rows),
                literal_keys=sum(row["literal_keys"] for row in rows),
                set_comparisons=sum(len(row["comparisons"]) for row in rows))
