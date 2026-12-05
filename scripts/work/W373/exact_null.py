"""Exact per-window source-shuffle probabilities for stationary context charts."""

from collections import Counter
from fractions import Fraction
from functools import lru_cache
from itertools import product, permutations
import json
from math import comb, prod
from time import perf_counter, process_time

from framing import ROOT
from replay import read_source
from replay_polarity import MODES, REGIONS, native_menus, physical


OUT = ROOT / "results/work/W373/exact_null.json"


def falling(n, take):
    if n < take:
        return 0
    return prod(range(n - take + 1, n + 1))


def signature(coverage, split):
    return tuple(sorted((sum(i < split for i in indices), sum(i >= split for i in indices))
                        for indices in coverage.values() if len(indices) > 1))


def inventories(lines):
    letters = sorted(set(lines[0] + lines[1]))
    left, right = map(Counter, lines)
    return tuple((left[letter], right[letter]) for letter in letters)


@lru_cache(maxsize=None)
def exact(shapes, inventory):
    types = sorted(Counter(shapes).items())
    starting = tuple(count for _, count in types)
    constrained = (sum(a for a, _ in shapes), sum(b for _, b in shapes))
    total = (sum(a for a, _ in inventory), sum(b for _, b in inventory))
    searchable = sorted(inventory, key=lambda count: count[0] + count[1], reverse=True)
    options = []
    for capacity in searchable:
        allowed = []
        for amount in product(*(range(1 + count) for _, count in types)):
            left = sum(shape[0] * n for (shape, _), n in zip(types, amount))
            right = sum(shape[1] * n for (shape, _), n in zip(types, amount))
            ways = falling(capacity[0], left) * falling(capacity[1], right)
            if ways:
                allowed.append((amount, ways))
        options.append(allowed)

    @lru_cache(maxsize=None)
    def visit(letter, available):
        if not any(available):
            return 1
        if letter == len(options):
            return 0
        result = 0
        for used, assignment in options[letter]:
            if all(a >= b for a, b in zip(available, used)):
                choices = prod(comb(a, b) for a, b in zip(available, used))
                result += assignment * choices * visit(letter + 1, tuple(a - b for a, b in zip(available, used)))
        return result

    denominator = falling(total[0], constrained[0]) * falling(total[1], constrained[1])
    return Fraction(visit(0, starting), denominator)


@lru_cache(maxsize=None)
def directly(shapes, inventory):
    """Assign labeled equality groups in order, drawing their slots sequentially."""
    if not shapes:
        return Fraction(1)
    left, right = shapes[-1]
    remaining = (sum(a for a, _ in inventory), sum(b for _, b in inventory))
    denominator = falling(remaining[0], left) * falling(remaining[1], right)
    numerator = Fraction(0)
    for index, (a, b) in enumerate(inventory):
        if a >= left and b >= right:
            update = inventory[:index] + ((a - left, b - right),) + inventory[index + 1:]
            numerator += falling(a, left) * falling(b, right) * directly(shapes[:-1], tuple(sorted(update)))
    return numerator / denominator


def tiny_audit():
    evaluated = 0
    for n, m in product(range(1, 4), repeat=2):
        for tape in product(range(3), repeat=n + m):
            groups = {label: [i for i, value in enumerate(tape) if value == label] for label in set(tape)}
            shapes = signature(groups, n)
            for upper, lower in product(range(n + 1), range(m + 1)):
                known = (("a",) * upper + ("b",) * (n - upper), ("a",) * lower + ("b",) * (m - lower))
                inv = inventories(known)
                p = exact(shapes, inv)
                assert p == directly(shapes, tuple(sorted(inv)))
                orders = [set(permutations(line)) for line in known]
                positives = 0
                for left, right in product(*orders):
                    plain = left + right
                    positives += all(len({plain[i] for i in placements}) == 1 for placements in groups.values())
                assert p == Fraction(positives, len(orders[0]) * len(orders[1]))
                evaluated += 1
    return evaluated


def rational(value):
    return [value.numerator, value.denominator]


def run():
    start = perf_counter()
    cpu_start = process_time()
    units = read_source()["letter"]
    bodies, types, cuts = physical()
    polarity = json.loads((ROOT / "results/work/W373/polarity.json").read_text(encoding="utf-8"))
    probability_rows = []
    expected = {}
    max_probability = {}
    histogram = {}
    direct_checks = 0
    selected = None
    for mode in MODES:
        for pair, panel, cut, start_cell, stop_cell, regions, encoded in native_menus(bodies, types, cuts, units, mode):
            if process_time() - cpu_start >= 300:
                raise TimeoutError("exact marginal CPU cap")
            group = encoded[0]
            split = len(units[pair][0])
            shapes = signature(group, split)
            inv = inventories(units[pair])
            probability = exact(shapes, inv)
            if len(shapes) <= 7:
                assert probability == directly(shapes, tuple(sorted(inv)))
                direct_checks += 1
            for region in REGIONS:
                if region not in regions:
                    continue
                key = "/".join((mode, pair, region))
                expected[key] = expected.get(key, Fraction(0)) + probability
                max_probability[key] = max(max_probability.get(key, Fraction(0)), probability)
                histogram.setdefault(key, Counter())[shapes] += 1
            record = dict(model=mode, pair=pair, panel=panel, cut=cut, shapes=shapes, probability=rational(probability))
            probability_rows.append(record)
            if mode == "direction" and pair == "A" and (panel, cut) == ("E2", 83):
                assert len(shapes) == 1
                repeated = [indices for indices in group.values() if len(indices) > 1]
                selected = dict(record, support=[start_cell, stop_cell], constrained_cells=[
                    [start_cell + i for i in positions] for positions in repeated],
                    constrained_units=[[(units[pair][0] + units[pair][1])[i] for i in positions]
                                       for positions in repeated], distinct_keys=len(group))
    by_stratum = {}
    for mi, mode in enumerate(MODES):
        for pi, pair in enumerate("AB"):
            for ri, region in enumerate(REGIONS):
                key = "/".join((mode, pair, region))
                counts = [draw[mi][ri][2 * pi] for draw in polarity["null"]["draw_counts"]]
                mean = Fraction(sum(counts), len(counts))
                by_stratum[key] = dict(expected=rational(expected[key]), sample_mean=rational(mean),
                                       sample_range=[min(counts), max(counts)], min_any=rational(max_probability[key]),
                                       max_any=rational(min(Fraction(1), expected[key])),
                                       distinct_partition_shapes=len(histogram[key]))
    assert selected is not None
    p = Fraction(*selected["probability"])
    shape, = selected["shapes"]
    inv = inventories(units["A"])
    elementary = Fraction(sum(falling(a, shape[0]) * falling(b, shape[1]) for a, b in inv),
                          falling(len(units["A"][0]), shape[0]) * falling(len(units["A"][1]), shape[1]))
    assert elementary == p
    receipt = {"selected": selected, "by_stratum": by_stratum, "windows": probability_rows,
               "direct_checks": direct_checks, "tiny_exhaustive_cases": tiny_audit(),
               "runtime_seconds": perf_counter() - start, "cpu_seconds": process_time() - cpu_start}
    OUT.write_text(json.dumps(receipt, ensure_ascii=False, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"selected": selected, "by_stratum": by_stratum, "direct_checks": direct_checks,
                      "tiny_exhaustive_cases": receipt["tiny_exhaustive_cases"], "runtime_seconds": receipt["runtime_seconds"]}))


if __name__ == "__main__":
    run()
