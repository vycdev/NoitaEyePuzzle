"""Exhaust small physical decks to audit cube coverage and disjointness."""

from itertools import combinations, permutations
import json
from random import Random

from cc1976_run import check_witness
from cs1984_cubes import LEVELS, CubePlan, pattern_key
from cs1984_run import BINARY, WORK, command, native
from ft1578_runtime import awake, read
from sb1982_run import make_packet
from sb1982_toys import named_sites
from su1981_toys import derangements, physical_decode, physical_encode


def toy(seed, n, width):
    rng = Random(seed)
    a = n // 2
    for _ in range(100):
        q = rng.sample(range(n), n)
        parity = rng.randrange(2)
        sites = rng.sample(range(parity, n, 2), a)
        support = sorted(rng.sample(range(n), width))
        move = list(rng.choice(list(derangements(n, support))))
        words = [[a - 1, x] + rng.choices(range(a), k=14) for x in range(a)]
        cipher = physical_encode(words, tuple(q), move, sites)
        if len({g for row in cipher for g in row}) == n:
            return cipher, dict(q=q, sites=sites, separator_row=move, plaintext=words)
    raise ValueError("Toy never exposed all reset glyphs")


def oracle(packet, end):
    cipher, crib = packet["ciphertext"], packet["crib"]
    n, width = packet["n"], packet["width"]
    # Each toy starts with a literal space. In the zero gauge its
    # ciphertext glyph therefore occupies reset slot zero.
    first = cipher[0][0]
    other = sorted(set(range(n)) - {first})
    bank = tuple(range(0, n, 2))
    moves = [move for support in combinations(range(n), width)
             for move in derangements(n, support)]
    accepted = set()
    for rest in permutations(other):
        if awake() >= end:
            raise TimeoutError("Toy oracle reached the Stage 1 awake deadline")
        q = (first, *rest)
        for move in moves:
            decoded = physical_decode(cipher, q, move, bank, 0)
            if decoded is not None:
                sites = named_sites(crib, decoded, 0)
                if sites is not None:
                    accepted.add((q, move, sites))
    return accepted


def signature(key):
    return tuple(tuple(key[field]) for field in ("q", "separator_row", "sites"))


def as_key(sig):
    return dict(zip(("q", "separator_row", "sites"), sig, strict=True))


def validate(end):
    rows = []
    for i in range(12):
        seed = 19840000 + i
        n = 6 if i < 8 else 8
        width = 2 + i % (3 if n == 6 else 2)
        k = 2 + i % 5
        cipher, answer = toy(seed, n, width)
        packet, _ = make_packet(cipher, answer["plaintext"], n, n // 2, width, k, "pattern")
        plan = CubePlan(packet)
        expected = oracle(packet, end)
        assert signature(pattern_key(answer, k, plan.space)) in expected
        spans = {}
        for level in LEVELS:
            assigned = {}
            for sig in expected:
                values = plan.classify(level, as_key(sig))
                assigned.setdefault(values, set()).add(sig)
            seen = set()
            count = exhausted = 0
            cubes = list(plan.cubes(level))
            assert set(assigned) <= set(cubes) and len(cubes) == len(set(cubes))
            for count, values in enumerate(cubes, start=1):
                paths = plan.prepare(WORK / "toys" / f"{i:02}-{level}-{count:03}", level, values)
                native(command(BINARY, paths, 30, end, 0), end)
                status = read(paths["receipt"])
                case = read(paths["input"])
                assert status["exhausted"], (i, level, values, status)
                exhausted += 1
                found = set()
                for line in paths["keys"].read_text().splitlines():
                    key = json.loads(line)
                    check_witness(case, key, set())
                    assert plan.classify(level, key) == values
                    found.add(signature(key))
                assert status["saved_witnesses"] == status["mechanical_keys"] == len(found)
                assert found == assigned.get(values, set()) and not (seen & found), (
                    i, level, values, found, assigned.get(values))
                seen.update(found)
            assert seen == expected
            spans[level] = dict(cubes=count, exhausted=exhausted, keys=len(seen),
                                occupied_cubes=len(assigned), variables=plan.variables(level))
        rows.append(dict(seed=seed, n=n, width=width, k=k, oracle_keys=len(expected), levels=spans))
    return rows
