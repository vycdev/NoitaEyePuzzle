"""Exact subset and occupancy census for one side of the quartet test."""

import json
import math
import time
from collections import Counter
from fractions import Fraction
from itertools import permutations
from pathlib import Path

from quartet_screen import LEAVES, TreeBank, count, digest, protocol_digest, save, utc
from replay import catalogue, code, graph_quartets
from root_census import fraction_value


INFORMATIVE_COUNTS = (4, 8, 12, 16, 24, 40, 60)
RATES = (Fraction(1), Fraction(1, 4), Fraction(1, 8))


def relabel(signature, labels):
    renamed = [code([tuple(labels[int(i)] for i in part) for part in split.split("|")])
               for split in signature]
    return frozenset(renamed)


def orbits(signatures):
    remaining = set(signatures)
    while remaining:
        representative = min(remaining, key=lambda x: sorted(x))
        orbit = {relabel(representative, perm) for perm in permutations(LEAVES)}
        assert orbit <= remaining
        yield tuple(sorted(representative)), len(orbit)
        remaining -= orbit


def subset_profile(signature, signatures, reference):
    n = len(signature)
    supports = [sum(1 << i for i, t in enumerate(signatures) if s in t) for s in signature]
    full = (1 << len(signatures)) - 1
    allowed = [full] * (1 << n)
    ref_overlap = [sum(1 << i for i, s in enumerate(signature) if s in tree) for tree in reference]
    by_size = [Counter() for _ in range(n + 1)]
    examples = {}
    for mask in range(1 << n):
        if mask:
            low = mask & -mask
            allowed[mask] = allowed[mask ^ low] & supports[low.bit_length() - 1]
        survivors = count(allowed[mask])
        assert survivors == sum(mask & occupied == mask for occupied in ref_overlap)
        size = count(mask)
        by_size[size][survivors] += 1
        examples.setdefault((size, survivors == 1), mask)
    smallest = min(size for size, histogram in enumerate(by_size) if histogram[1])
    most_ambiguous = max(size for size, histogram in enumerate(by_size) if sum(histogram.values()) > histogram[1])

    def example(size, decisive):
        mask = examples[size, decisive]
        return dict(splits=[s for i, s in enumerate(signature) if (mask >> i) & 1],
                    survivors=[sorted(tree) for i, tree in enumerate(signatures) if (allowed[mask] >> i) & 1])

    return dict(subset_count=len(allowed), histograms=[dict(sorted(h.items())) for h in by_size],
                unique_subsets=[h[1] for h in by_size], smallest_decisive=smallest,
                largest_ambiguous=most_ambiguous, decisive_example=example(smallest, True),
                largest_ambiguous_example=example(most_ambiguous, False),
                four_split_ambiguity=example(4, False) if (4, False) in examples else None)


def onto_counts(limit):
    previous = [1] + [0] * 15
    for k in range(limit + 1):
        via_inclusion = [sum((-1) ** (r - j) * math.comb(r, j) * j ** k for j in range(r + 1))
                         for r in range(16)]
        assert previous == via_inclusion
        assert sum(math.comb(15, r) * n for r, n in enumerate(previous)) == 15 ** k
        yield previous
        previous = [0] + [r * (previous[r] + previous[r - 1]) for r in range(1, 16)]


def probabilities(onto, unique):
    exact = []
    for k, counts in enumerate(onto):
        denom = 15 ** k
        adequate = Fraction(sum(math.comb(15, r) * counts[r] for r in range(4, 16)), denom)
        adequate_unique = Fraction(sum(unique[r] * counts[r] for r in range(4, 16)), denom)
        exact.append((adequate, adequate_unique))

    def row(adequate, id_rate):
        return dict(adequate=fraction_value(adequate), adequate_and_unique=fraction_value(id_rate),
                    unique_given_adequate=fraction_value(id_rate / adequate) if adequate else None)

    dense = {k: row(*exact[k]) for k in INFORMATIVE_COUNTS}
    sparse = {}
    for p in RATES:
        weighted = [Fraction(), Fraction()]
        for k in range(26):
            mass = math.comb(25, k) * p ** k * (1 - p) ** (25 - k)
            for i, value in enumerate(exact[k]):
                weighted[i] += mass * value
        sparse[str(p)] = row(*weighted)
    return dense, sparse


def main():
    started = utc()
    clock = time.perf_counter()
    signatures = sorted({frozenset(s) for s in TreeBank().signatures}, key=sorted)
    reference = {frozenset(graph_quartets(tree)) for tree in catalogue().values()}
    assert set(signatures) == reference and len(reference) == 105
    masks = list(onto_counts(max(INFORMATIVE_COUNTS)))
    rows = []
    for representative, orbit in orbits(signatures):
        outcome = subset_profile(representative, signatures, reference)
        dense, sparse = probabilities(masks, outcome["unique_subsets"])
        rows.append(dict(signature=representative, orbit_size=orbit, informative_counts=dense,
                         first_seam_flank_sparsity=sparse, **outcome))
    assert sorted(row["orbit_size"] for row in rows) == [15, 90]
    payload = dict(started_utc=started, ended_utc=utc(), wall_seconds=time.perf_counter() - clock,
                   script_sha256=digest(Path(__file__)), protocol_sha256=protocol_digest(
                       "Follow-up 2 — How many informative sites identify a side?"),
                   exact_subset_count=sum(row["subset_count"] for row in rows), shapes=rows)
    save("side_density.json", payload)
    print(json.dumps({row["orbit_size"]: {"largest_ambiguous": row["largest_ambiguous"],
                                          "smallest_decisive": row["smallest_decisive"],
                                          "four_split_unique_subsets": row["unique_subsets"][4],
                                          "prob_adequate_25": {
                                              k: [v["adequate"]["decimal"],
                                                  v["adequate_and_unique"]["decimal"]]
                                              for k, v in row["first_seam_flank_sparsity"].items()}}
                      for row in rows}, indent=2))


if __name__ == "__main__":
    main()
