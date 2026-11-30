"""Exhaustive physical oracles at actual support sizes and both frame settings."""
from collections import Counter
from itertools import permutations
from random import Random

from bv2128_pool import packet, pool
from bv2128_protocol import CONSISTENT, REFUTED, RANGES, SEED, check


def legal_keys(case):
    """Enumerate in the space-zero gauge, eliminating only forced key entries.

    The calibration row observes a full turn of one ordinary reader, a single
    space, then at least n-3 reads of the ordinary reader on the moved deck.
    For each possible site of that reader, the full turn pins the reset and the
    post-space reads pin move arcs. Try every unpinned arc bijection, then
    replay every row and every supplied token independently.
    """
    from sb2005_oracle import independent_decode

    n, count = case["n"], case["reader_count"]
    cipher, cribs = case["ciphertext"], case["pattern"]
    turn = cipher[0]
    space, ordinary = count - 1, cribs[0][0]
    assert cribs[0] == [ordinary] * n + [space] + [ordinary] * (len(turn) - n - 1)
    assert len(set(turn[:n])) == n
    found = Counter()
    for site in range(1, n):
        reset = [turn[(p - site) % n] for p in range(n)]
        if reset[0] != turn[n]:
            continue
        locations = {g: p for p, g in enumerate(reset)}
        sites = {ordinary: site, space: 0}
        for row, crib in zip(cipher, cribs, strict=True):
            label, position = crib[0], locations[row[0]]
            if sites.setdefault(label, position) != position:
                break
        else:
            if len(sites) != len(set(sites.values())) or len(sites) != count:
                continue
            arcs = {(site + i) % n: (locations[glyph] - 1) % n
                    for i, glyph in enumerate(turn[n + 1:])}
            if len(set(arcs.values())) != len(arcs):
                continue
            destinations = sorted(set(range(n)) - arcs.keys())
            sources = sorted(set(range(n)) - set(arcs.values()))
            assert len(sources) == len(destinations) <= 3
            for assignment in permutations(sources):
                move = arcs | dict(zip(destinations, assignment, strict=True))
                row = [move[p] for p in range(n)]
                readers = [sites[a] for a in range(count)]
                named = dict(ciphertext=cipher, prefixes=cribs)
                if independent_decode(named, reset, readers, row) is not None:
                    found[sum(p != q for p, q in enumerate(row))] += 1
    return dict(sorted(found.items()))


def toys():
    from jc1962_toys import toy_encode
    from jl1966_cases import pattern

    for variant, widths in (
        ("V1", (*range(4, 8), *range(17, 25), 8, 16, 25)),
        ("V2", (*range(8, 17), 7, 17, 12)),
    ):
        for i, width in enumerate(widths):
            rng = Random(f"{SEED}/toy/{variant}/{i}")
            n = 27 if variant == "V1" else 19
            count = 2 if variant == "V1" else 4
            space = count - 1
            sites = [*rng.sample(range(1, n), space), 0]
            reset = rng.sample(range(n), n)
            move = list(range(n))
            support = rng.sample(range(n), width)
            while any(move[p] == p for p in support):
                shuffled = rng.sample(support, len(support))
                for p, source in zip(support, shuffled, strict=True):
                    move[p] = source
            short_move_observation = i % 2 == 0 and any(
                low <= width <= high for low, high in RANGES[variant])
            calibration = [0] * n + [space] + [0] * (n - 3 * short_move_observation)
            tails = [[0, 0, space, 0], [0, 0, 0, space]] if variant == "V1" else [
                [1, 0, space, 0], [2, 0, 0, space]]
            plain = [calibration, *tails]
            glyphs = toy_encode(sites, reset, move, plain)
            prefixes = [row[:] for row in plain]
            if variant == "V2" and i == len(widths) - 1:
                # Break the equality partition while keeping all labels in the crib.
                prefixes[1][0] = 0
                prefixes[1][-1] = 1
            crib = pattern(prefixes, space)[0]
            case = packet(glyphs, crib, variant, n=n, readers=count)
            yield dict(variant=variant, toy=i, planted_support=width), case


def audit(archive, stop):
    cases, expected = [], {}
    for info, case in toys():
        check(stop)
        oracle = legal_keys(case)
        options = [k for k in oracle if any(lo <= k <= hi for lo, hi in RANGES[info["variant"]])]
        expected[info["variant"], info["toy"]] = dict(case=case, oracle=oracle, allowed=options)
        cases.append((info, case))
    with pool(archive, "variant-toys") as workers:
        rows = list(workers.run(cases, stop))
    assert len(rows) == len(expected)
    summary = {}
    for row in rows:
        index = row["variant"], row["toy"]
        comparison = expected[index]
        options = comparison["allowed"]
        row["matches"] = (row["status"] == CONSISTENT and row["consistent_size"] in options
                          if options else row["status"] == REFUTED)
        row.update(comparison)
    for variant in RANGES.keys() - {"base"}:
        group = [row for row in rows if row["variant"] == variant]
        covered = sorted({size for row in group for size in row["allowed"]})
        assert covered == [size for lo, hi in RANGES[variant] for size in range(lo, hi + 1)]
        summary[variant] = dict(tested=len(group), matches=sum(row["matches"] for row in group),
                                feasible=sum(bool(row["allowed"]) for row in group),
                                refuted=sum(not row["allowed"] for row in group),
                                enumerated_keys=sum(sum(row["oracle"].values()) for row in group),
                                checked_support_sizes=covered,
                                worker_cpu_s=sum(row["cpu_s"] for row in group))
    return rows, summary
