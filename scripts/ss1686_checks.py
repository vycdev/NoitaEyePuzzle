"""Exhaust the tiny prefix and suffix key sets under both restrictions."""

from dataclasses import replace
from pathlib import Path
from random import Random
import sys

from pysat.solvers import Cadical300

from cl1466_engine import LayoutCase
from ds1484_checks import banks, signature
from fm1577_common import encrypt
from fm1577_encoding import opening_root
from ft1578_runtime import write
from sn1674_replay import Replay
from sp1665_checks import literal, packet
from sp1665_search import extract, model_values, prefix_case, stock
from ss1686_worker import check_prefix, pin_rows, reject_suffix, restrict_radius


def enumerate_arm(case, crop, root, guess, restriction, exhaustive_prefix=False):
    with Cadical300() as solver:
        pool, _ = stock(solver, crop, root)
        if pool.names is None:
            return {}, 0
        if type(restriction) is int:
            restrict_radius(pool, guess, restriction)
        else:
            pin_rows(pool, guess, restriction)
        values = model_values(solver)
        data = packet(case)
        traced = Replay(data)
        found = {}
        failed = 0
        while solver.solve():
            key, pushes, text = extract(pool, data, values)
            check_prefix(pool, key)
            sig = signature(key["q"], key["T"])
            assert sig not in found
            if text is not None or exhaustive_prefix:
                found[sig] = tuple(map(tuple, text)) if text is not None else None
                pool.block(key, pushes)
            else:
                reject_suffix(pool, traced, key, pushes, values)
                failed += 1
        return found, failed


def run():
    seed = 1686002
    rng = Random(seed)
    rows = []
    for i in range(12):
        n, a = (6, 2) if i % 2 == 0 else (7, 3)
        sites = [n * x // a for x in range(a)]
        menu = banks(n, tuple(sites))
        key = [list(rng.choice(choices)) for choices in menu]
        q = rng.sample(range(n), n)
        for _ in range(300):
            cuts = [rng.randrange(2, 7) for _ in range(3)]
            text = [[rng.randrange(a) for _ in range(cut + 3)] for cut in cuts]
            cipher = encrypt(text, q, key, sites)
            if len({g for body, cut in zip(cipher, cuts, strict=True) for g in body[:cut]}) == n:
                break
        else:
            raise AssertionError("Tiny generator failed to observe every glyph in the prefix")
        crib = [b[:cut] + [None]*3 for b, cut in zip(text, cuts, strict=True)]
        fixed = {s: q[s] for s in rng.sample(range(n), n-3)}
        case = LayoutCase(n, a, fixed, {0: key[0]}, cipher, crib, "", "", sites)
        if i % 3 == 0:
            mutated = [body[:] for body in cipher]
            mutated[0][-1] = (mutated[0][-1] + 1) % n
            case = replace(case, ciphertext=mutated)
        crop = prefix_case(case)
        root = opening_root(crop, "L1249")
        oracle, checked = literal(case, crop)
        assert oracle
        guess = [row[:] for row in key] if i % 3 == 1 else [list(rng.choice(x)) for x in menu]
        sizes, passed, blocked = [], 0, 0
        for radius in (0, 1, 6):
            expected = {sig: value for sig, value in oracle.items()
                        if sum(list(row) != g for row, g in zip(sig[1], guess, strict=True)) <= radius}
            actual, _ = enumerate_arm(case, crop, root, guess, radius, exhaustive_prefix=True)
            assert actual == expected, (i, radius, "prefix")
            expected = {sig: value for sig, value in expected.items() if value is not None}
            actual, failed = enumerate_arm(case, crop, root, guess, radius)
            assert actual == expected, (i, radius, "suffix")
            sizes.append(len(actual))
            blocked += failed
        for pins in ((1,), tuple(range(a))):
            expected = {sig: value for sig, value in oracle.items() if value is not None
                        and all(list(sig[1][j]) == guess[j] for j in pins)}
            valid, failed = enumerate_arm(case, crop, root, guess, pins)
            assert valid == expected, (i, pins)
            passed += len(valid)
            blocked += failed
        rows.append(dict(case=i, literal_keys=checked, prefix_keys=len(oracle),
                         arm_R_replays_by_radius=sizes, arm_P_replays=passed, failed_suffix_clauses=blocked))
    assert sum(row["failed_suffix_clauses"] for row in rows)
    assert any(row["arm_P_replays"] for row in rows)
    write(Path(sys.argv[1]), dict(status="PASS", seed=seed, cases=rows,
                                 literal_keys=sum(row["literal_keys"] for row in rows),
                                 radius_comparisons=36, pin_comparisons=24))


if __name__ == "__main__":
    run()
