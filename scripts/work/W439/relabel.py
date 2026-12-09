"""Use shared atlas relabellings as the structure-preserving null."""

from collections import Counter
from itertools import combinations
from random import Random
import time

from common import OUTPUT, Q, SEED, raw_affine_grid, read, total_cpu, write
from replay import independent_agreement


def score(atlas):
    return [
        (int(len({(x + y) % Q for x, y in pairs}) == len(pairs)), max(raw_affine_grid(Q, pairs)))
        for pairs in atlas
    ]


def independent(atlas):
    rows = []
    for pairs in atlas:
        duplicates = any((x + y - u - v) % Q == 0 for (x, y), (u, v) in combinations(pairs, 2))
        rows.append((int(not duplicates), independent_agreement(Q, pairs)))
    return rows


def reduce_rows(rows):
    return tuple(map(sum, zip(*rows)))


def holm(counts, n):
    p = [(v + 1) / (n + 1) for v in counts]
    first, second = sorted(range(2), key=p.__getitem__)
    adjusted = [0, 0]
    adjusted[first] = min(1.0, 2 * p[first])
    adjusted[second] = max(p[second], adjusted[first])
    return p, adjusted


def main():
    begun = time.monotonic()
    cpu_begin = total_cpu()
    rows = read(OUTPUT / "atlas.json")["rows"]
    atlas = [list(map(tuple, row["arrows"])) for row in rows]
    observed_rows = score(atlas)
    assert observed_rows == independent(atlas)
    observed = reduce_rows(observed_rows)
    rng = Random(SEED + 5)
    trials = []
    for i in range(999):
        labels = rng.sample(range(Q), Q)
        relabelled = [[(labels[x], labels[y]) for x, y in pairs] for pairs in atlas]
        scores = score(relabelled)
        if i < 39 or i == 998:
            assert scores == independent(relabelled)
        trials.append(reduce_rows(scores))
    affine_replays = 0
    a_values = [(1, b) for b in range(Q)] + [(a, 0) for a in range(1, Q)]
    for a, b in a_values:
        mapping = [(a * x + b) % Q for x in range(Q)]
        relabelled = [[(mapping[x], mapping[y]) for x, y in pairs] for pairs in atlas]
        assert score(relabelled) == observed_rows
        affine_replays += 1
    counts = [sum(candidate[j] >= observed[j] for candidate in trials) for j in range(2)]
    raw, adjusted = holm(counts, len(trials))
    histograms = [dict(Counter(row[j] for row in trials)) for j in range(2)]
    cpu = total_cpu() - cpu_begin
    assert cpu <= 60
    write("relabel.json", {"observed": dict(zip([r["id"] for r in rows], observed_rows)),
                           "statistic_order": ["distinct_sum_rows", "sum_affine_agreements"],
                           "observed_statistics": observed, "sample_count": len(trials),
                           "samples": trials, "histograms": histograms, "tail_counts": counts,
                           "p": raw, "holm_p": adjusted, "affine_replays": affine_replays,
                           "independent_atlas_replays": 41, "cpu_seconds": cpu,
                           "seconds": time.monotonic() - begun})


if __name__ == "__main__":
    main()
