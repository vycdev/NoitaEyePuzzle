"""Exhaust normalized physical keys for small guarded and unguarded puzzle decks."""

from itertools import combinations, permutations
import json
from random import Random

from cs1984_cubes import pattern_key
from cs1984_toys import signature
from ft1578_runtime import ROOT, awake, read, verify
from gs1989_plants import allowed_sites, protected_check
from gs1989_run import WORK
from sb1982_run import make_packet
from sb1982_toys import named_sites
from su1981_run import move_support
from su1981_toys import derangements, physical_decode, physical_encode


def toy(seed, n, a, width, guarded):
    rng = Random(seed)
    banks = [sites for sites in combinations(range(n), a)
             if all((r + 1) % n not in sites for r in sites)]
    for _ in range(200):
        sites = rng.sample(rng.choice(banks), a)
        legal = allowed_sites(n, sites)
        support = sorted(rng.sample(legal if guarded else range(n), width))
        if not guarded and set(support) <= set(legal):
            continue
        q = tuple(rng.sample(range(n), n))
        move = rng.choice(list(derangements(n, support)))
        words = [[a - 1, x] + rng.choices(range(a), k=20) for x in range(a)]
        cipher = physical_encode(words, q, move, sites)
        if len({g for row in cipher for g in row}) == n:
            if guarded:
                protected_check(cipher, sites, move)
            return cipher, dict(q=q, sites=sites, separator_row=move, plaintext=words)
    raise RuntimeError("No toy with all reset glyphs observed")


def oracle(packet, end):
    n, a, width = (packet[x] for x in ("n", "a", "width"))
    cipher, crib = packet["ciphertext"], packet["crib"]
    # Every row starts with a known space at site zero. Enumerate the rest of
    # the reset, then every independent bank, guarded support and derangement.
    first = cipher[0][0]
    others = sorted(set(range(n)) - {first})
    shapes = []
    for tail in combinations(range(1, n), a - 1):
        bank = (0, *tail)
        if any((r + 1) % n in bank for r in bank):
            continue
        for support in combinations(allowed_sites(n, bank), width):
            shapes.extend((bank, pull) for pull in derangements(n, support))
    keys = set()
    for tail in permutations(others):
        if awake() >= end:
            raise TimeoutError("Toy oracle reached the stage deadline")
        reset = (first, *tail)
        for bank, pull in shapes:
            decoded = physical_decode(cipher, reset, pull, bank, 0)
            if decoded is not None and (sites := named_sites(crib, decoded, 0)) is not None:
                assert physical_encode([[sites.index(p) for p in row] for row in decoded],
                                       reset, pull, sites) == cipher
                keys.add((reset, pull, sites))
    return keys


def validate(end, first_seed=19890000):
    from gs1989_census import Census, mask, replay_guarded

    outcomes = []
    for i in range(20):
        guarded = i < 16
        seed = first_seed + i
        n, a, width = ((6, 2, 2), (7, 2, 2), (7, 2, 3), (8, 3, 2))[i % 4]
        block_size = (2, 3, 2, 4)[i % 4]
        k = 2 + i % 5
        cipher, answer = toy(seed, n, a, width, guarded)
        packet, _ = make_packet(cipher, answer["plaintext"], n, a, width, k, "pattern")
        expected = oracle(packet, end)
        planted = signature(pattern_key(answer, k, a - 1))
        assert (planted in expected) == guarded
        supports = {mask(move_support(key[1])) for key in expected}
        census = Census(packet, WORK / "toys" / str(seed), end, block_size=block_size, key_limit=0)
        run = census.run()
        assert run["status"] == "COMPLETE", (seed, run)
        for block in run["blocks"]:
            frontier = read(ROOT / verify(block["frontier"])["path"])
            for support in supports:
                matches = sum(not (inside & ~support or support & ~possible) for inside, possible in frontier)
                assert matches == 1, (seed, block["block"], support, matches)
        assert {inside for inside, possible in census.frontier if inside == possible} >= supports
        found = set()
        for terminal in run["terminal_reads"]:
            assert terminal["solver"] in ("KEYLESS", "EXHAUSTED_WITH_KEYS")
            conditioned = read(ROOT / verify(terminal["files"]["input"])["path"])
            with (ROOT / verify(terminal["files"]["keys"])["path"]).open() as stream:
                for line in stream:
                    key = json.loads(line)
                    replay_guarded(conditioned, key)
                    key_id = signature(key)
                    assert key_id not in found, (seed, key_id)
                    found.add(key_id)
        assert found == expected, (seed, len(found), len(expected), found - expected, expected - found)
        outcomes.append(dict(seed=seed, guarded_plant=guarded, n=n, a=a, width=width, k=k,
                             block_size=block_size, keys=len(found), supports=len(supports),
                             frontier_checks=len(expected) * len(run["blocks"]),
                             counts=[row["survivors"] for row in run["blocks"]],
                             frontiers=[row["frontier"] for row in run["blocks"]],
                             witnesses=[entry["files"]["keys"] for entry in run["terminal_reads"]
                                        if entry["keys"]]))
    return outcomes
