"""Exhaust all physical keys for twelve six-card Separator practice decks."""

from itertools import combinations, permutations
import json
from random import Random

from cc1976_run import check_witness
from ft1578_runtime import awake, pin, read
from sb1982_run import BINARY, WORK, case_paths, command, make_packet, native, prepare_branch
from su1981_run import move_support
from su1981_toys import derangements, physical_decode, physical_encode


def make_toy(seed, width):
    rng = Random(seed)
    n, a = 6, 3
    for _ in range(100):
        q = tuple(rng.sample(range(n), n))
        parity = rng.randrange(2)
        sites = rng.sample(range(parity, n, 2), a)
        support = sorted(rng.sample(range(n), width))
        pull = rng.choice(list(derangements(n, support)))
        words = [[2, x] + rng.choices(range(a), k=14) for x in range(a)]
        cipher = physical_encode(words, q, pull, sites)
        if len({g for row in cipher for g in row}) == n:
            return cipher, words, q, pull, tuple(sites)
    raise RuntimeError("Could not draw a toy with all reset glyphs observed")


def named_sites(crib, decoded, space):
    names = {len({c for row in crib for c in row if c is not None}) - 1: space}
    used = {space}
    for clues, readers in zip(crib, decoded, strict=True):
        for x, p in zip(clues, readers, strict=True):
            if x is None:
                continue
            if x in names:
                if names[x] != p:
                    return None
            elif p in used:
                return None
            else:
                names[x] = p
                used.add(p)
    return tuple(names[x] for x in range(len(names)))


def oracle(cipher, width, crib, choices, end):
    accepted = {tag: set() for tag in choices}
    moves = [(set(support), move) for support in combinations(range(6), width)
             for move in derangements(6, support)]
    for q in permutations(range(6)):
        if awake() >= end:
            raise TimeoutError("Toy oracle reached the Stage 1 deadline")
        parity = q.index(cipher[0][0]) % 2
        bank = tuple(range(parity, 6, 2))
        # Every toy begins with a literal space.
        space = q.index(cipher[0][0])
        for support, move in moves:
            decoded = physical_decode(cipher, q, move, bank, space)
            if decoded is None:
                continue
            sites = named_sites(crib, decoded, space)
            if sites is None:
                continue
            for tag, (inside, outside) in choices.items():
                if inside <= support and not outside & support:
                    accepted[tag].add((q, move, sites))
    return accepted


def validate(end):
    results = []
    for i in range(12):
        seed, width = 19820000 + i, 2 + i % 3
        cipher, words, q, pull, sites = make_toy(seed, width)
        support = set(move_support(pull))
        outside = set(range(6)) - support
        choices = {"unknown": (set(), set()),
                   "partial": ({min(support)}, {min(outside)}),
                   "full": (support, outside),
                   "wrong": ({min(outside)}, set())}
        k = 2 + i % 6
        packet, _ = make_packet(cipher, words, 6, 3, width, k, "pattern")
        expected = oracle(cipher, width, packet["crib"], choices, end)
        planted = q, pull, sites
        for tag, (inside, excluded) in choices.items():
            case = packet | {"support_in": sorted(inside), "support_out": sorted(excluded)}
            paths = prepare_branch(WORK / "toys" / f"{i:02}-{tag}", case)
            with paths["errors"].open("w") as errors:
                native(command(BINARY, paths, 60, end, 0), end, stderr=errors)
            status = read(paths["receipt"])
            assert status["exhausted"], (i, tag, status)
            found = set()
            for line in paths["keys"].read_text().splitlines():
                key = json.loads(line)
                moved = set(move_support(key["separator_row"]))
                assert inside <= moved and not excluded & moved and len(moved) == width
                check_witness(case, key, set())
                found.add((tuple(key["q"]), tuple(key["separator_row"]), tuple(key["sites"])))
            assert found == expected[tag], (i, tag, found, expected[tag])
            assert status["mechanical_keys"] == status["saved_witnesses"] == len(found)
            assert (planted in found) == (tag != "wrong")
            results.append(dict(seed=seed, width=width, k=k, arm=tag, exact_keys=len(found),
                                membership_nodes=status["membership_nodes"],
                                bridge_groups=status["bridge_groups"], nodes=status["nodes"],
                                cpu_seconds=status["cpu_seconds"],
                                wire=pin(paths["wire"]), keys=pin(paths["keys"])))
    return results
