"""Compute the exact W362 conditional support, with and without indicator anchors."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import combinations, product
from math import comb, prod

from replay import ORDER, OUT, ROOT, marker_read, reconstruct

DIGITS = range(5)
SIDES = ("east", "west")


def row_pools(panel, disjoint):
    observed = set(panel["selected"])
    pools = defaultdict(list)
    needed = Counter()
    for anchor in panel["down_tips"]:
        picked = anchor["index"] in observed
        needed[anchor["pair"]] += picked
        if anchor["index"] > 0 and anchor["fourth"] is not None and not (disjoint and picked):
            pools[anchor["pair"]].append(anchor["fourth"][2])
    return [(pair, n, pools[pair]) for pair, n in sorted(needed.items()) if n]


def panel_distribution(pools):
    counts = {(0, 0, 0, 0, 0): 1}
    for _, needed, available in pools:
        choices = Counter(tuple(sample.count(digit) for digit in DIGITS)
                          for sample in combinations(available, needed))
        combined = Counter()
        for before, before_weight in counts.items():
            for added, added_weight in choices.items():
                state = tuple(a + b for a, b in zip(before, added))
                combined[state] += before_weight * added_weight
        counts = combined
    result = Counter()
    for counts_by_digit, weight in counts.items():
        result[sum(comb(n, 2) for n in counts_by_digit)] += weight
    assert sum(result.values()) == prod(comb(len(pool), n) for _, n, pool in pools)
    return result


def side_distribution(histograms):
    combined = Counter({0: 1})
    for histogram in histograms:
        updated = Counter()
        for before, a in combined.items():
            for score, b in histogram.items():
                updated[before + score] += a * b
        combined = updated
    return combined


def row_options(rows, disjoint):
    canonical, anchors = reconstruct(rows)
    mark = int(canonical[0][-1])
    selected = {i for i, _ in marker_read(anchors, mark)}
    by_pair = defaultdict(list)
    for entry in anchors:
        if entry["index"] and entry["fourth"] is not None:
            by_pair[entry["pair"]].append((entry["index"], entry["fourth"][2]))
    options = []
    for group in by_pair.values():
        count = sum(i in selected for i, _ in group)
        if count:
            valid = [digit for i, digit in group if i not in selected or not disjoint]
            options.append(list(combinations(valid, count)))
    return options


def direct_side_distribution(messages, side, disjoint):
    options = [(name, pool) for name in ORDER if name.startswith(side)
               for pool in row_options(messages[name]["rows"], disjoint)]
    assert prod(len(pool) for _, pool in options) <= 1_000_000, "direct replay budget"
    histogram = Counter()
    for choices in product(*(pool for _, pool in options)):
        per_panel = defaultdict(list)
        for (name, _), digits in zip(options, choices):
            per_panel[name].extend(digits)
        score = sum(a == b for digits in per_panel.values() for a, b in combinations(digits, 2))
        histogram[score] += 1
    return histogram


def tail_record(histogram, threshold):
    exact = Fraction(sum(n for score, n in histogram.items() if score >= threshold),
                     sum(histogram.values()))
    adjusted = min(1, len(SIDES) * exact)
    return {"tail": str(exact), "adjusted_tail": str(adjusted), "decimal": float(adjusted)}


def audit(extraction, messages, disjoint):
    pools = {name: row_pools(entry, disjoint) for name, entry in extraction["panels"].items()}
    infeasible = [[name, pair] for name, strata in pools.items()
                  for pair, n, available in strata if len(available) < n]
    if infeasible:
        return {"infeasible": infeasible}

    sides = {}
    for side in SIDES:
        hist = side_distribution(panel_distribution(rows) for name, rows in pools.items()
                                 if name.startswith(side))
        direct = direct_side_distribution(messages, side, disjoint)
        assert hist == direct, (side, disjoint)
        observed = extraction["test"]["sides"][side]["observed"]
        sides[side] = {
            "histogram": dict(sorted(hist.items())),
            "joint_draws": sum(hist.values()),
            "observed": observed,
            "observed_upper_tail": tail_record(hist, observed),
            "maximum_attainable": max(hist),
            "best_attainable_upper_tail": tail_record(hist, max(hist)),
        }
    return {
        "pools": {name: [dict(pair=pair, selected=n, eligible=len(pool),
                              frequencies=[pool.count(digit) for digit in DIGITS])
                         for pair, n, pool in rows] for name, rows in pools.items() if rows},
        "sides": sides,
    }


def main():
    extraction = json.loads((OUT / "extraction.json").read_text())
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    result = {name: audit(extraction, messages, disjoint)
              for name, disjoint in (("primary", False), ("disjoint", True))}
    (OUT / "exact_nulls.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
