"""Compare the exact windows and both bounded check paths to literal keys."""
from itertools import product
from random import Random

import numpy as np

from cl1466_engine import LayoutCase
from ds1484_packets import encrypt
from ft1578_runtime import awake
from rr1697_rank import FilteredRanking
from rr1697_windows import (LEVELS, WindowBank, choose_windows, contains_pattern, direct_patterns,
                            release_row, sound_row)
from wt1694_checks import literal_moves


def literal_feasible(case, windows, moves):
    # Follow physical positions in each window starting from distinct names.
    # A bijection back to the observed glyphs exists iff both maps agree.
    anchors = {}
    for m, lo, hi in windows:
        anchor = (m, lo) if lo else (-1, 0)
        if anchor not in anchors:
            anchors[anchor] = (case.names.copy(), {value: key for key, value in case.names.items()}) if not lo else ({}, {})
        label, slot = anchors[anchor]
        deck = list(range(case.n))
        for t in range(lo, hi):
            x, glyph = case.crib[m][t], case.ciphertext[m][t]
            origin = deck[case.readers[x]]
            if label.setdefault(origin, glyph) != glyph or slot.setdefault(glyph, origin) != origin:
                return False
            if t + 1 < hi:
                deck = [deck[(old + 1) % case.n] for old in moves[x]]
    return True


def audit():
    rng = Random(1697006)
    ranker = FilteredRanking()
    report = []
    for deck, alphabet in ((7, 3), (8, 3), (9, 3), (9, 2), (10, 2), (11, 2)):
        readers = [deck * i // alphabet for i in range(alphabet)]
        banks = [list(map(tuple, literal_moves(deck, x, readers))) for x in range(alphabet)]
        moves = [list(rng.choice(rows)) for rows in banks]
        q = rng.sample(range(deck), deck)
        # Include an opening with a single focus operation surrounded by
        # fixed operations, then two overlapping unknown-reset windows.
        text = [[0, 1, 0, 0, 1, alphabet - 1, 0, 1, 0],
                [0, 1, 0, alphabet - 1, 0, 1, 0, 1, 0],
                [alphabet - 1, 0, 1, 0, 0, 1, 0, 1, 0]]
        cipher = encrypt(text, q, moves, readers)
        crib = [line.copy() for line in text]
        crib[1][-1] = None
        case = LayoutCase(deck, alphabet, {1: q[1]}, {0: moves[0]}, cipher, crib, "-", "-", readers)
        probabilities = np.array([[rng.random() for _ in range(deck)] for _ in range(deck)])
        comparisons = []
        for focus in range(1, alphabet):
            windows = sorted(set(choose_windows(case, focus) + [(0, 2, 8), (0, 2, 9)]))
            feasible = [rows for rows in product(*banks) if literal_feasible(case, windows, rows)]
            accepted = {key[focus] for key in feasible}
            assert tuple(moves[focus]) in accepted
            direct = direct_patterns(case, windows, focus)
            with WindowBank(case, windows) as bank:
                for row in banks[focus]:
                    allowed = bank.solver.solve(assumptions=[lit for _, lit in bank.assumptions(focus, row)])
                    assert allowed == (row in accepted), (deck, focus, row, "sound window")
                    assert not (allowed and contains_pattern(row, direct)), (deck, focus, row, "direct")
            probe = sound_row(case, focus, probabilities, ranker, awake() + 15)
            ranked, full_count = ranker.row(case, focus, probabilities, [], len(banks[focus]))
            assert full_count == len(banks[focus])
            assert {tuple(row) for row in ranked} == set(banks[focus])
            filtered, count = ranker.row(case, focus, probabilities, probe["patterns"], full_count)
            assert filtered == [row for row in ranked if not contains_pattern(row, probe["patterns"])]
            assert count == len(filtered) == probe["survivors"]
            production_windows = choose_windows(case, focus)
            production_feasible = [rows for rows in product(*banks)
                                   if literal_feasible(case, production_windows, rows)]
            assert all(not contains_pattern(rows[focus], probe["patterns"]) for rows in production_feasible)
            assert tuple(moves[focus]) in map(tuple, filtered)

            # Exercise release under a feasible companion cut and an
            # adversarial companion cut, without allowing either to prune.
            verdicts = []
            for planted_companions in (True, False):
                rankings = [list(map(list, options)) for options in banks]
                for x, options in enumerate(rankings):
                    if x in (0, focus):
                        continue
                    original = moves[x]
                    options.remove(original)
                    options.insert(0 if planted_companions else len(options), original)
                rankings[focus] = filtered
                expected = {rows[focus] for rows in production_feasible if all(
                    list(rows[x]) in rankings[x][:2] for x in range(1, alphabet) if x != focus)}
                release = release_row(case, focus, production_windows, rankings, awake() + 10)
                for proof in release["checks"]:
                    support = any(tuple(row) in expected for row in filtered[:proof["level"]])
                    if proof["status"] != "UNKNOWN":
                        assert (proof["status"] == "SAT") == support, (deck, focus, proof, expected)
                if release["level"] != 2:
                    assert release["checks"][0]["status"] == "UNSAT"
                verdicts.append(release)
            comparisons.append(dict(row=focus, full_menu=full_count, exact_supported=len(accepted),
                                    refuted_by_production=probe["refuted"], release=verdicts))
        report.append(dict(cards=deck, alphabet=alphabet, literal_keys=int(np.prod(list(map(len, banks)))),
                           rows=comparisons))
    assert any(row["refuted_by_production"] for case in report for row in case["rows"])
    return dict(status="PASS", seed=1697006, cases=report)
