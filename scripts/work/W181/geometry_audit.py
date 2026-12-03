"""Prove the frozen transfer rule's support bound on fixed atlas neighborhoods."""

import json
import random
import time
from collections import Counter
from itertools import combinations, product
from math import prod

from audit import REPEAT_PAIRS, digits, kernel, no_double, predicts_all, read_physical
from run import CSV_PATH, JSON_PATH, ROOT, read_atlas, read_ciphertext
from scan import CUT, HOLD, NAMES, WIDTH, arrows, predict

OUTPUT = ROOT / "results/work/W181/geometry.json"


def census(seq, starts):
    # Intersect two independently enumerated physical lag-pair lists.
    starts = set(starts)
    outer = {at for at in starts if seq[at] == seq[at + 5]}
    inner = {at for at in starts if seq[at + 2] == seq[at + 4]}
    both = outer & inner
    accepted = {at for at in both if kernel(seq[at:at + WIDTH]) == REPEAT_PAIRS}
    direct = {at for at in starts if kernel(seq[at:at + WIDTH]) == REPEAT_PAIRS}
    assert accepted == direct
    return {
        "windows": len(starts), "outer": len(outer), "inner": len(inner),
        "both": sorted(both), "motifs": sorted(accepted),
    }


def count_completions(distinct, unknown):
    # Of 83 labels, distinct-unknown arrows remain known. Choosing the
    # missing distinct arrow targets in source-label order is injective.
    unused = 83 - distinct + unknown
    return prod(range(unused - unknown + 1, unused + 1))


def sharpness():
    motif = (0, 1, 2, 3, 2, 0)
    rng = random.Random(181806)
    checks = []

    for size in range(5):
        for retained in combinations(range(4), size):
            background = list(range(4, 4 + 19 - size)) + list(retained)
            core = background[:9] + list(motif) + background[9:]
            excess = len(core) - len(set(core))
            assert len(core) == 25 and no_double(core) and excess == 2 + size
            assert set(core[:9] + core[15:]) & set(motif) == set(retained)

            for _ in range(2):
                chart_a = rng.sample(range(83), 83)
                chart_b = rng.sample(range(83), 83)
                x, y = [tuple(chart[label] for label in core) for chart in (chart_a, chart_b)]
                assert kernel(x) == kernel(y)
                observed_slots = (x[9:15], y[9:15])
                masked = arrows(x, y, 9)
                assert predict(*observed_slots, masked) == (size == 4)
                p, q = (tuple(map(digits, row)) for row in (x, y))
                aligned = [(a, b) for at, (a, b) in enumerate(zip(p, q)) if not 9 <= at < 15]
                assert predicts_all(p[9:15], q[9:15], aligned) == (size == 4)
                assert kernel(p[9:15]) == REPEAT_PAIRS
                checks.append((retained, excess, count_completions(len(set(core)), 4 - size)))

    bounds = Counter()
    for length in range(7):
        for tail in product(range(5), repeat=length):
            core = motif + tail
            if no_double(core):
                excess = len(core) - len(set(core))
                hosted = len(set(tail) & set(motif))
                assert hosted <= min(4, excess - 2)
                bounds[excess, hosted] += 1
    return {"two_chart_controls": checks, "exhaustive_tail_counts": sorted(bounds.items())}


def main():
    start = time.perf_counter()
    atlas = read_atlas()
    full, _ = read_ciphertext()
    triples, _ = read_physical(JSON_PATH, CSV_PATH, full)
    body_census = {
        name: census(cells, range(CUT, len(cells) - WIDTH + 1))
        for name, cells in triples.items()
    }

    charts = []
    votes = set()
    for pid, a, lo, b, hi, size in atlas:
        left, right = triples[a][lo:lo + size], triples[b][hi:hi + size]
        assert kernel(left) == kernel(right)
        distinct = len(set(left))
        excess = size - distinct
        h_max = min(4, excess - 2)
        assert h_max >= 0  # all published atlas cores have at least three repeats
        local_a = census(triples[a], range(lo, lo + size - WIDTH + 1))
        local_b = census(triples[b], range(hi, hi + size - WIDTH + 1))
        a_offsets = {at - lo for at in local_a["motifs"]}
        b_offsets = {at - hi for at in local_b["motifs"]}
        assert a_offsets == b_offsets
        possible_mapped = []
        possible_literal = []
        for offset in a_offsets:
            u, v = left[offset:offset + WIDTH], right[offset:offset + WIDTH]
            keep = [(x, y) for at, (x, y) in enumerate(zip(left, right))
                    if not offset <= at < offset + WIDTH]
            if predicts_all(u, v, keep):
                possible_mapped.append(offset)
            if u == v:
                possible_literal.append(offset)
        if a in HOLD and b in HOLD and (possible_mapped or possible_literal):
            votes.add((a, b))
        charts.append({
            "row": pid, "bodies": [a, b], "width": size, "distinct": distinct,
            "excess": excess, "max_anchored_given_motif": h_max,
            "minimum_chart_completions_given_motif": count_completions(distinct, 4 - h_max),
            "left": local_a, "right": local_b,
            "possible_mapped_offsets": sorted(possible_mapped),
            "possible_literal_offsets": sorted(possible_literal),
            "literal_core_cells": sum(x == y for x, y in zip(left, right)),
        })

    report = {
        "body_census": body_census,
        "charts": charts,
        "certified_upper_bound_on_null_pair_support": len(votes),
        "sharpness": sharpness(),
        "wall_seconds": time.perf_counter() - start,
    }
    OUTPUT.write_text(json.dumps(report, indent=2, sort_keys=True) + "\n")
    print(json.dumps({"body_census": body_census,
                     "possible_pairs": len(votes),
                     "wall_seconds": report["wall_seconds"]}))


if __name__ == "__main__":
    main()
