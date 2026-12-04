"""Price the W283 bit placebo under a legal random chart correspondence."""

import argparse
import json
import time
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import permutations, product
from math import prod

from primary283 import ANCHORS, ARMS, OUT, RESULTS, SEEDS, clock, fingerprint, read, write
from replay283 import codes, direct_mask


def classes(labels):
    seen = {}
    return tuple(seen.setdefault(label, len(seen)) for label in labels)


def layout(views):
    a, _, c = views
    return classes(a[i - 2] for i in (2, 4, 8)), classes(c[j - 12] for j in (32, 36))


def all_bits(a, c, match):
    return sum((match[left] == right) << k for k, (left, right) in enumerate(product(a, c)))


def is_partial_map(a, c, value):
    edges = {}
    forwards, backwards = {}, {}
    for k, (left, right) in enumerate(product(a, c)):
        related = bool(value & (1 << k))
        if edges.setdefault((left, right), related) != related:
            return False
        if related:
            if forwards.setdefault(left, right) != right:
                return False
            if backwards.setdefault(right, left) != left:
                return False
    return True


def falling(total, length):
    return prod(range(total - length + 1, total + 1))


@lru_cache(maxsize=None)
def distribution(a, c, inventory):
    r, n = max(a) + 1, max(c) + 1
    weights = Counter()
    for choice in product(range(-1, n), repeat=r):
        used = [target for target in choice if target != -1]
        if len(set(used)) == len(used):
            weights[all_bits(a, c, choice)] += falling(inventory - n, r - len(used))
    denominator = falling(inventory, r)
    assert sum(weights.values()) == denominator
    direct = Counter(all_bits(a, c, candidate)
                     for candidate in permutations(range(inventory), r))
    assert direct == weights
    assert set(weights) == {value for value in range(64) if is_partial_map(a, c, value)}
    return weights, denominator


def same_weight(weights, actual):
    count = bin(actual).count("1")
    return {mask: n for mask, n in weights.items() if bin(mask).count("1") == count}


def product_weights(bits, total):
    return {value: prod(p if value & (1 << i) else total - p for i, p in enumerate(bits))
            for value in range(64)}


@lru_cache(maxsize=None)
def candidate_mask(text):
    typed = codes(text)
    return direct_mask(typed, typed)


def accumulate(row, names, truth, weights, denominator, legal):
    queries = Counter(candidate_mask(text) for text in names)
    row["expected_singletons"] += Fraction(sum(n for mask, n in weights.items() if queries[mask] == 1),
                                           denominator)
    if truth is not None:
        row["expected_truths_retained"] += Fraction(weights.get(candidate_mask(truth), 0)
                                                   if truth in names else 0, denominator)
    row["expected_invalid_bit_vectors"] += Fraction(sum(n for mask, n in weights.items() if mask not in legal),
                                                   denominator)


def empty_stats():
    return {key: Counter() for key in ("uniform_full_chart", "uniform_same_bit_count", "column_shuffle")}


def pick(stats, names, truth, layout_key, inventory, actual, placebo=None):
    a, c = layout_key
    weights, denominator = distribution(a, c, inventory)
    assert actual in weights and is_partial_map(a, c, actual)
    accumulate(stats["uniform_full_chart"], names, truth, weights, denominator, weights)
    local = same_weight(weights, actual)
    accumulate(stats["uniform_same_bit_count"], names, truth, local, sum(local.values()), weights)
    if placebo is not None:
        accumulate(stats["column_shuffle"], names, truth, *placebo, weights)
    return weights


def serialize(value):
    return {key: {metric: {"value": float(p), "exact": str(p)} for metric, p in row.items()}
            for key, row in value.items() if row}


def primary_results(language, inventory):
    main = read(RESULTS / f"primary_{language}.json")
    source = OUT / f"packets_{language}.json"
    assert fingerprint(source) == read(RESULTS / f"seal_{language}.json")["packets"]
    packets = read(source)
    counts = {arm: Counter() for arm in ARMS}
    expectations = {arm: empty_stats() for arm in ARMS}
    for arm in ARMS:
        total = main["aggregate"][arm]["zero"]["complete"]
        counts[arm]["queries"] = total
        if not total:
            continue
        true_links = [main["actual_bits"][arm].get(f"{i}:{j}:1", 0) for i, j in ANCHORS]
        law = product_weights(true_links, total), total ** len(ANCHORS)
        assert sum(law[0].values()) == law[1]
        for key, report in main["cases"].items():
            if report["arm"] != arm:
                continue
            packet = packets[key]
            weights = pick(expectations[arm], report["candidate_sets"]["zero"],
                           report["truth"] if arm == "copy" else None,
                           layout(packet["views"]), inventory, packet["actual"], law)
            counts[arm]["invalid_real"] += packet["actual"] not in weights
            counts[arm]["invalid_fixed_permutation"] += packet["permuted"] not in weights
            counts[arm]["actual_zero"] += packet["actual"] == 0
    return counts, {key: serialize(value) for key, value in expectations.items()}


def census_results(language, inventory):
    census = read(RESULTS / f"census_{language}.json")
    path = OUT / f"census_witnesses_{language}.jsonl"
    assert fingerprint(path) == census["witness_stream"]
    counts, estimates = {}, {}
    with path.open(encoding="utf-8") as contents:
        for line in contents:
            row = json.loads(line)
            if set(row["arms"]) == {"copy", "removed"} and len(row["removed_options"]["zero"]) != 1:
                continue
            observed = [body["body_glyphs"][16 + a:16 + b]
                        for body, (a, b) in zip(row["generating"], ((2, 32), (2, 30), (12, 40)))]
            current_layout = layout(observed)
            for arm in row["arms"]:
                if arm == "copy":
                    continue
                menu = row["removed_options" if arm == "removed" else "options"]
                if len(menu["zero"]) != 1:
                    continue
                count, stats = counts.setdefault(arm, Counter()), estimates.setdefault(arm, empty_stats())
                pick(stats, menu["zero"], None, current_layout, inventory, row["profiles"][0])
                count["baseline_false"] += 1
                count["actual_retained"] += len(menu["six"]) == 1
                count["actual_zero"] += row["profiles"][0] == 0
    for arm, count in counts.items():
        assert count["baseline_false"] == census["cohorts"][arm]["settings"]["zero"]["singletons"]
        assert count["actual_retained"] == (
            count["baseline_false"] - census["cohorts"][arm]["settings"]["six"]["eliminated_baseline"]
        )
    return counts, {key: serialize(value) for key, value in estimates.items()}


def run(language):
    start, t0 = clock(), time.process_time()
    manifest = OUT / f"answers_{language}.json"
    assert fingerprint(manifest) == read(RESULTS / f"primary_{language}.json")["answers_digest"]
    first = next(iter(read(manifest)["answers"].values()))
    inventory = len(first["intact"][0]["chart_in_inventory_order"])
    primary_counts, primary_laws = primary_results(language, inventory)
    census_counts, census_laws = census_results(language, inventory)
    report = {
        "language": language, "start": start, "end": clock(), "cpu_seconds": time.process_time() - t0,
        "inventory": inventory, "layout_cache": distribution.cache_info()._asdict(),
        "primary_counts": primary_counts, "primary_expected_counts": primary_laws,
        "census_counts": census_counts, "census_expected_counts": census_laws,
        "protocol": fingerprint(OUT / "protocol_followup_3.md"),
    }
    write(RESULTS / f"chart_null_{language}.json", report)
    print(language, primary_counts, census_counts, report["cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=tuple(SEEDS))
    run(parser.parse_args().language)
