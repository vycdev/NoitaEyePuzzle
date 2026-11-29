"""Finite checks for anonymous cube semantics and counting."""
from itertools import combinations, pairwise
from random import Random

from jc1962_cases import replay
from jc1962_toys import toy_encode
from jl1966_cases import at_zero, hide
from wj1969_model import next_key
from wj1969_toys import exhaustive

from ws2051_sites import SeparatedBanks, build, initial_ranks
from ws2051_worker import sorted_witness


def separated(sites, n):
    return all(b - a >= 2 for a, b in pairwise(sorted(sites))) and max(sites) <= n - 2


def check_banks():
    audited = 0
    for n, ordinary in ((7, 2), (9, 3), (13, 4)):
        rng = Random(2051000 + n)
        for attempt in range(12):
            domains = initial_ranks(n, ordinary)
            if attempt:
                domains = [[p for p in row if rng.randrange(5)] for row in domains[:-1]] + [[0]]
            occupied = [] if attempt % 3 else [2]
            empty = [] if attempt % 2 else [n - 2]
            gap = [(p, (p + 2) % n) for p in [0, 3, n - 2] if attempt % 4 == 0]
            expected = [
                bank for bank in combinations(range(1, n), ordinary)
                if separated((*bank, 0), n) and set(occupied) <= set(bank) and
                not set(empty).intersection(bank) and
                all(p not in (*bank, 0) or q not in (*bank, 0) for p, q in gap) and
                all(p in row for p, row in zip(bank, domains[:-1], strict=True))
            ]
            model = SeparatedBanks(n, domains, occupied, empty, gap)
            for k in (1, 2, 3):
                assert set(model.cubes(k)) == {cube for bank in expected for cube in combinations(bank, k)}
                audited += 1
    return audited


def check_keys(frozen):
    cases = []
    for trial in range(6):
        rng = Random(2051030 + trial)
        n = 7 if trial % 2 == 0 else 6
        sites = [2, 5 if n == 7 else 4, 0]
        deck = rng.sample(range(n), n)
        move = list(range(n))
        a, b = rng.sample(range(n), 2)
        move[a], move[b] = b, a
        text = [rng.choices(range(3), k=17) for _ in range(2)]
        text[1][4:13] = text[0][5:14]
        ciphertext = toy_encode(sites, deck, move, text)
        case = at_zero(hide(dict(n=n, width=2, reader_count=3, ciphertext=ciphertext, prefixes=[[], []])))
        spans = [(0, 5, 1, 4, 9)]
        expected = [w for w in exhaustive(case, spans) if separated(w["sites"], n)]
        assert any(w["sites"] == sites for w in expected)
        legal = list(SeparatedBanks(n, initial_ranks(n, 2)).cubes(2))
        cubes = [(), (sites[1],), tuple(sites[:-1]), (1,), *[s for s in legal if list(s) != sites[:-1]]]
        baseline = frozen.build(case, spans, "first", separated=True)
        try:
            unchanged = next_key(baseline)
        finally:
            baseline.solver.delete()
        for cube in cubes:
            model = build(case, spans, cube)
            try:
                found = next_key(model)
            finally:
                model.solver.delete()
            matching = [w for w in expected if set(cube) <= set(w["sites"])]
            assert bool(found) == bool(matching), (trial, cube)
            if not cube:
                assert found == unchanged
            if found:
                assert found["sites"][:len(cube)] == list(cube)
                check = sorted_witness(found)
                assert check in matching
                replay(case, check)
            cases.append(dict(trial=trial, cards=n, cube=cube, key_classes=len(matching),
                              status="KEY" if found else "KEYLESS"))
    assert any(row["status"] == "KEYLESS" and min(row["cube"]) > 1 for row in cases)
    return cases
