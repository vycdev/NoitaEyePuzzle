"""Key-free numerical fork certificates in synthetic prefix tries."""

from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

import replay
import samples
import selector
from model import BASE_KEYS, OUT, PALETTES, RADIX, TRAIN, read, rng_for, utc, write


def width_needed(ranks, radix):
    ordered = sorted(set(ranks))
    if len(ordered) < 2:
        return 0
    return radix - max(b - a for a, b in zip(ordered, [*ordered[1:], ordered[0] + radix]))


def allowable_masks(radix, width):
    return [sum(1 << ((rank - letter) % radix) for letter in range(width + 1))
            for rank in range(radix)]


def biases(ranks, allowed):
    result = (1 << len(allowed)) - 1
    for rank in ranks:
        result &= allowed[rank]
    return result


def short_certificate(ranks, radix, limit):
    anchor = min(ranks)
    signed = [((rank - anchor + radix // 2) % radix - radix // 2, rank) for rank in ranks]
    for distance, rank in signed:
        if abs(distance) > limit:
            return tuple(sorted((anchor, rank)))
    low, high = min(signed), max(signed)
    assert high[0] - low[0] > limit
    triple = tuple(sorted({anchor, low[1], high[1]}))
    assert 2 <= len(triple) <= 3
    return triple


def check_subsets():
    reports = []
    for radix, limits in ((8, (1, 2, 3)), (RADIX, (25, 28))):
        universe = range(radix)
        for limit in limits:
            allowed = allowable_masks(radix, limit)
            count = Counter()
            sets = (combinations(universe, 3) if radix == RADIX else
                    (trial for n in range(1, radix + 1) for trial in combinations(universe, n)))
            first = None
            for ranks in sets:
                count["tested"] += 1
                valid = biases(ranks, allowed)
                assert bool(valid) == (width_needed(ranks, radix) <= limit)
                if valid:
                    continue
                count["failed"] += 1
                candidate = short_certificate(ranks, radix, limit)
                assert not biases(candidate, allowed)
                if len(ranks) == 3 and all(biases(pair, allowed) for pair in combinations(ranks, 2)):
                    count["triples_with_all_pairs_legal"] += 1
                    if first is None:
                        first = ranks
            reports.append({"chart": radix, "limit": limit, "counts": count,
                            "first_pairwise_survivor": first})
    return reports


def forks(wire, size, charts):
    nodes = defaultdict(set)
    for body in wire:
        for index in range(1, len(body)):
            nodes[tuple(body[:index])].add(body[index])
    constraints = allowable_masks(RADIX, size - 1)
    first, obstructed = None, 0
    for prefix, labels in sorted(nodes.items(), key=lambda item: (len(item[0]), item[0])):
        if len(labels) < 2:
            continue
        last = prefix[-1]
        ranks = [label - (label > last) for label in sorted(labels)]
        assert ranks == [charts[last].index(label) for label in sorted(labels)]
        common_bias = biases(ranks, constraints)
        width = width_needed(ranks, RADIX)
        assert bool(common_bias) == (width <= size - 1)
        if common_bias:
            continue
        obstructed += 1
        best = next((subset for n in (2, 3) for subset in combinations(ranks, n)
                     if not biases(subset, constraints)), None)
        assert best is not None
        short = short_certificate(ranks, RADIX, size - 1)
        assert not biases(short, constraints)
        if first is None:
            first = {"depth": len(prefix), "width": width, "deletion_ranks": best,
                     "observed_glyphs": [charts[last][r] for r in best],
                     "previous_glyph": last}
    return first, obstructed


def pressure_forks():
    books = samples.load_books()
    counts = samples.counts_for(books)
    tables, models = selector.tables_for(counts), replay.model_for(counts)
    charts = replay.charts_for(RADIX)
    output = []
    for language, size in PALETTES.items():
        starts = samples.Starts(books[language], TRAIN)
        pressure = read(OUT / f"pressure_{language}.json")
        base_keys = {tuple(triple) for triple in pressure["null_base_keys"]}
        arms = {arm: {"positive": 0, "counts": Counter(), "first": Counter(),
                      "representative": None, "distance": []} for arm in ("natural", "shared")}
        for ordinal, base in enumerate(BASE_KEYS):
            if base not in base_keys:
                continue
            seed = ("pressure", language, ordinal)
            natural = samples.plant(starts, seed, base=base)
            shared = samples.shared_opening(natural, starts, seed)
            for arm, plant in (("natural", natural), ("shared", shared)):
                acc = arms[arm]
                assert not forks(plant["wire"], size, charts)[0]
                acc["positive"] += 1
                distinct = [plant["wire"]]
                for i in (1, 2):
                    decoy = samples.null_wire(plant["wire"], distinct, (*seed, arm, i))["wire"]
                    distinct.append(decoy)
                    acc["distance"].append(samples.check_null(plant["wire"], decoy))
                    actual = selector.solve(decoy, tables)
                    assert not replay.check(decoy, actual, models)
                    for nomination, width in PALETTES.items():
                        first, _ = forks(decoy, width, charts)
                        acc["counts"][f"{nomination}_total"] += 1
                        if first is not None:
                            acc["counts"][f"{nomination}_obstructed"] += 1
                            acc["first"][nomination, first["depth"],
                                         len(first["deletion_ranks"])] += 1
                            if nomination == "FI" and acc["representative"] is None:
                                acc["representative"] = {"ordinal": ordinal, "null": i, **first}
        for arm, row in arms.items():
            assert row["distance"] == pressure["arms"][arm]["null_distances"]
            output.append({"language": language, "arm": arm, "plants_pass": row["positive"],
                           "nulls": len(row["distance"]), "counts": row["counts"],
                           "first": sorted(row["first"].items()),
                           "representative": row["representative"]})
    return output


def main():
    before = process_time()
    tiny = check_subsets()
    pressure = pressure_forks()
    write(OUT / "forks.json", {"utc": utc(), "cpu_seconds": process_time() - before,
                              "exact_rank_subsets": tiny, "training_pressure": pressure})


if __name__ == "__main__":
    main()
