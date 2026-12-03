"""Average the in-sample global bins over every shared tie-priority order."""

import json
from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import groupby, permutations
from math import factorial
from time import perf_counter

from followup import active, eligible_masks, partition
from overlap import EAST, INPUT, RESULT, extract
from replay import NAMES, load_layout


OUT = RESULT.parent / "tie_average.json"
CHART_SIZE, WIDTH = 25, 15
BIN_SCALE = 6
ALL_LABELS = range(CHART_SIZE)


def fit(panels):
    counts = Counter(mark for panel in panels for mark in panel)
    fixed, tied = {}, []
    start = 0
    descending = sorted(ALL_LABELS, key=lambda mark: -counts[mark])
    for _, group in groupby(descending, key=counts.__getitem__):
        marks = frozenset(group)
        bins = tuple(1 << (2 - min(rank // 8, 2)) for rank in range(start, start + len(marks)))
        if len(set(bins)) == 1:
            fixed.update((mark, bins[0]) for mark in marks)
        else:
            tied.append((marks, bins))
        start += len(marks)
    return fixed, tied


def rules(left, right, fits):
    """Keep tie groups that affect a scored value and the constants that do not tie."""
    groups = []
    priority = [{}, {}]
    stable = [0, 0]
    for side, (view, (fixed, tied)) in enumerate(zip((left, right), fits)):
        for mark in view:
            stable[side] |= fixed.get(mark, 0)
        for rule in tied:
            marks, _ = rule
            needed = marks.intersection(view)
            if not needed:
                continue
            if rule not in groups:
                groups.append(rule)
            for mark in needed:
                priority[side][mark] = groups.index(rule)
    return groups, priority, stable


def bit_jaccard(a, b):
    return BIN_SCALE * bin(a & b).count("1") // bin(a | b).count("1")


def expected(left, right, fits, deadline):
    groups, priority, stable = rules(left, right, fits)
    symbols = sorted({mark for marks, _ in groups for mark in marks})
    types = Counter((tuple(g for g, (marks, _) in enumerate(groups) if mark in marks),
                     priority[0].get(mark, -1), priority[1].get(mark, -1)) for mark in symbols)
    descriptions = tuple(types)
    initial = tuple(types.values())
    row_sizes = [len(marks) for marks, _ in groups]
    patterns = [pattern for _, pattern in groups]
    members = [[i for i, (membership, _, _) in enumerate(descriptions) if g in membership]
               for g in range(len(groups))]
    cells = 0

    @lru_cache(maxsize=None)
    def count(remaining, east, west):
        nonlocal cells
        cells += 1
        if cells >= 4_000_000 or (cells % 4096 == 0 and perf_counter() >= deadline):
            raise TimeoutError("frozen tie averaging cap")
        if not any(n and (e >= 0 or w >= 0) for n, (_, e, w) in zip(remaining, descriptions)):
            return factorial(sum(remaining)) * bit_jaccard(east, west)
        positions = [group_size - sum(remaining[i] for i in membership)
                     for group_size, membership in zip(row_sizes, members)]
        result = 0
        for i, n in enumerate(remaining):
            if n:
                _, e, w = descriptions[i]
                a = east | patterns[e][positions[e]] if e >= 0 else east
                b = west | patterns[w][positions[w]] if w >= 0 else west
                reduced = remaining[:i] + (n - 1,) + remaining[i + 1:]
                result += n * count(reduced, a, b)
        return result

    total = count(initial, *stable)
    count.cache_clear()
    return Fraction(total, BIN_SCALE * factorial(len(symbols))), symbols, cells


def brute_priority(east, west, datasets, symbols):
    """Enumerate all relevant priority permutations and re-sort the full charts."""
    counts = [Counter(mark for row in dataset for mark in row) for dataset in datasets]
    total = Fraction()
    others = [label for label in ALL_LABELS if label not in symbols]
    for prior in permutations(symbols):
        order = prior + tuple(others)
        views = []
        for observed, freq in zip((east, west), counts):
            ordered = sorted(order, key=lambda mark: -freq[mark])
            views.append({min(2, ordered.index(v) // 8) for v in observed})
        total += Fraction(len(views[0] & views[1]), len(views[0] | views[1]))
    return total / factorial(len(symbols))


def verify_controls(deadline):
    left = [list(range(7)) * 3 + list(range(7, 11)) * 2]
    right = [list(range(7)) * 3 + list(range(8, 12)) * 2]
    probes = (({7, 9, 10}, {8, 9, 11}, (left, right)),
              ({7, 9, 10}, {8, 9, 11}, (left + right, left + right)),
              ({1, 2}, {3, 4}, (left, right)))
    checked = []
    for east, west, datasets in probes:
        fits = tuple(map(fit, datasets))
        value, symbols, states = expected(east, west, fits, deadline)
        assert value == brute_priority(east, west, datasets, symbols)
        checked.append({"marks": len(symbols), "average": str(value), "states": states})
    return checked


def analyze(data, deadline):
    result, checks = [], Counter()
    states = Counter()
    pooled_fit = fit(data)
    for side, weight in eligible_masks(data):
        if perf_counter() >= deadline:
            raise TimeoutError("frozen tie averaging deadline")
        east, west = partition(data, side)
        left, right = fit(east), fit(west)
        pool_total = separate_total = local_total = Fraction()
        for x, y in zip(zip(*east), zip(*west)):
            e, w = set(x), set(y)
            local_total += 1 if len(e) <= 2 else Fraction(1, 2)
            for name, fits, datasets in (("pooled", (pooled_fit, pooled_fit), (data, data)),
                                         ("separate", (left, right), (east, west))):
                value, symbols, visited = expected(e, w, fits, deadline)
                states["total"] += visited
                states["max"] = max(states["max"], visited)
                states["combinations"] += 1
                if 1 <= len(symbols) <= 7 and checks[name] < 12:
                    assert value == brute_priority(e, w, datasets, symbols)
                    checks[name] += 1
                if name == "pooled":
                    pool_total += value
                else:
                    separate_total += value
        baseline = pool_total / WIDTH
        global_gain = separate_total / WIDTH - baseline
        local_gain = local_total / WIDTH - baseline
        result.append({"east": list(side), "multiplicity": weight, "pooled_global": str(baseline),
                       "side_global": str(separate_total / WIDTH), "side_column": str(local_total / WIDTH),
                       "global_gain": str(global_gain), "column_gain": str(local_gain),
                       "maximum_gain": str(max(global_gain, local_gain))})
    assert sum(checks.values()) >= 24
    physical = next(entry for entry in result if entry["east"] == [i for i in active(data) if i in EAST])
    comparison = Fraction(physical["maximum_gain"])
    rank = sum(entry["multiplicity"] for entry in result if Fraction(entry["maximum_gain"]) >= comparison)
    return {"status": "complete", "rank": rank, "physical": physical, "scores": result,
            "enumerated_cases": checks, "states": states}


def main():
    start = perf_counter()
    deadline = start + 600
    source = json.loads(INPUT.read_text())["messages"]
    _, lattice, _ = extract(source, (8,))
    _, independent, _, _, _, _ = load_layout((8,))
    assert lattice[8] == [independent[name][8] for name in NAMES]
    try:
        result = analyze(lattice[8], deadline)
        result["controls"] = verify_controls(deadline)
        samples = json.loads((RESULT.parent / "followup.json").read_text())["tie_order"]
        result["sampled_pooled_global_mean"] = str(sum(Fraction(row[3]) for row in samples) / len(samples))
    except TimeoutError:
        result = {"status": "UNKNOWN at frozen cap"}
    result["runtime_seconds"] = perf_counter() - start
    OUT.write_text(json.dumps(result, indent=2) + "\n")
    print(result["status"], "rank", result.get("rank"), "seconds", result["runtime_seconds"])


if __name__ == "__main__":
    main()
