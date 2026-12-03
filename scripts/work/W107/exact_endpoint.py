"""Replay the endpoint null by exact enumeration of joint row choices."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, permutations
from math import lcm, prod
from random import Random
from time import perf_counter

from replay import EYE_INTERVALS, physical_inputs
from screen import OUT, write_receipt

CAP = 500_000


def first_priority_law(menus):
    """Project a uniformly random priority onto the first start in each pool."""

    @lru_cache(maxsize=None)
    def outcomes(unresolved):
        if not unresolved:
            return {(): Fraction(1)}
        active = set().union(*(menus[i] for i in unresolved))
        law = defaultdict(Fraction)
        for start in sorted(active):
            assigned = tuple(i for i in unresolved if start in menus[i])
            later = tuple(i for i in unresolved if i not in assigned)
            for later_choices, chance in outcomes(later).items():
                outcome = tuple(sorted(later_choices + tuple((i, start) for i in assigned)))
                law[outcome] += chance / len(active)
        return law

    result = {tuple(start for i, start in outcome): p
              for outcome, p in outcomes(tuple(range(len(menus)))).items()}
    assert sum(result.values()) == 1
    return result


def test_joint_law():
    rng = Random(2026120310750)
    for _ in range(96):
        menus = [set(rng.sample(range(5), k)) for k in (3, 3, 2)]
        brute = Counter(tuple(next(start for start in order if start in pool) for pool in menus)
                        for order in permutations(range(5)))
        assert first_priority_law(menus) == {k: Fraction(v, 120) for k, v in brute.items()}


def candidate_rows(bodies, geometry, min_repeats, base_widths, complete):
    rows = {}
    for panel, pair, first, stop in geometry:
        widths = set(base_widths)
        if complete and stop - first >= 12:
            widths.add(stop - first)
        menus = {}
        for width in sorted(widths):
            options = []
            for start in range(first, stop - width + 1):
                if any(start + width > a and start < b for a, b in EYE_INTERVALS[panel]):
                    continue
                unit = bodies[panel][start:start + width]
                if width - len(set(unit)) >= min_repeats:
                    options.append(start)
            if first in options:
                menus[width] = options
        if menus:
            rows[panel, pair] = menus
    return rows


def signatures(body, widths, starts):
    shapes = {}
    for width, start in zip(widths, starts):
        unit = body[start:start + width]
        counts = Counter(unit)
        kernel = tuple((i, j) for i, j in combinations(range(width), 2) if unit[i] == unit[j])
        shapes[width] = tuple(unit), counts, Counter(counts.values()), kernel
    return shapes


def row_options(bodies, rows):
    result = []
    for (panel, pair), menus in rows.items():
        widths = tuple(menus)
        law = first_priority_law(list(menus.values()))
        denominator = lcm(*(chance.denominator for chance in law.values()))
        options = [(int(chance * denominator), signatures(bodies[panel], widths, starts))
                   for starts, chance in law.items()]
        assert sum(weight for weight, _ in options) == denominator
        result.append((panel, pair, widths, denominator, options))
    return sorted(result, key=lambda row: (len(row[-1]), row[0], row[1]))


def pair_tables(rows):
    tables = {}
    denominator = 0
    for j, (panel, _, widths, _, options) in enumerate(rows):
        for i, (other, _, previous_widths, _, previous_options) in enumerate(rows[:j]):
            common = sorted(set(widths).intersection(previous_widths)) if panel != other else []
            denominator += len(common)
            values = []
            for _, first in previous_options:
                ordered = []
                for _, second in options:
                    hits = 0
                    for width in common:
                        a, ah, ap, ak = first[width]
                        b, bh, bp, bk = second[width]
                        # The all-offset literal envelope independently proves zero literal hits.
                        assert not (a != b and ah == bh)
                        hits += ap == bp and ak != bk
                    ordered.append(hits)
                values.append(ordered)
            tables[i, j] = len(common), values
    return denominator, tables


def exact_tail(bodies, menus, numerator, expected_pairs, perfect_only):
    rows = row_options(bodies, menus)
    possible = prod(len(row[-1]) for row in rows)
    possibilities = prod(row[3] for row in rows)
    eligible, tables = pair_tables(rows)
    assert eligible == expected_pairs
    if not perfect_only and possible > CAP:
        return {"status": "UNKNOWN", "product_support": possible}

    selected = []
    counts = Counter()
    visited = 0

    def walk(depth, weight, hits):
        nonlocal visited
        if depth == len(rows):
            counts[hits] += weight
            return
        for option, (multiplicity, _) in enumerate(rows[depth][-1]):
            visited += 1
            if perfect_only and visited > CAP:
                raise OverflowError
            added = 0
            for i, prev_option in enumerate(selected):
                required, matrix = tables[i, depth]
                new_hits = matrix[prev_option][option]
                if perfect_only and new_hits != required:
                    break
                added += new_hits
            else:
                selected.append(option)
                walk(depth + 1, weight * multiplicity, hits + added)
                selected.pop()

    try:
        walk(0, 1, 0)
    except OverflowError:
        return {"status": "UNKNOWN", "product_support": possible, "visited": CAP}
    if perfect_only:
        assert numerator == eligible
        assert all(count == numerator for count in counts)
    else:
        assert sum(counts.values()) == possibilities
    tail = Fraction(sum(n for k, n in counts.items() if k >= numerator), possibilities)
    return {
        "status": "EXACT", "product_support": possible, "visited": visited,
        "row_supports": [(panel, pair, len(options), n) for panel, pair, _, n, options in rows],
        "numerator_threshold": numerator, "conditional_comparisons": eligible,
        "weighted_count_denominator": possibilities, "weights_by_profile_hits": dict(sorted(counts.items())),
        "tail": [tail.numerator, tail.denominator, float(tail)],
    }


def main():
    began = perf_counter()
    test_joint_law()
    bodies, rows = physical_inputs()
    ext = json.loads((OUT / "extensions.json").read_text(encoding="utf-8"))["relaxed"]
    longer = json.loads((OUT / "longer.json").read_text(encoding="utf-8"))["longer_prefix_test"]
    one = candidate_rows(bodies, rows, 1, (6, 8, 10), False)
    long = candidate_rows(bodies, rows, 2, (12, 14, 16), True)
    assert Counter(len(pool) for items in one.values() for pool in items.values()) == {
        int(size): n for size, n in ext["offsets"]["0"]["endpoint_pool_sizes"].items()
    }
    assert long == {tuple(row): {w: starts for w, starts in items}
                    for row, items in longer["active_endpoints"]}
    one_counts = ext["offsets"]["0"]["counts"]
    results = {
        "one_repeat": exact_tail(bodies, one, sum(row[3] for row in one_counts),
                                 sum(row[1] for row in one_counts), True),
        "longer": exact_tail(bodies, long, sum(row[3] for row in longer["counts"]),
                              sum(row[1] for row in longer["counts"]), False),
        "monte_carlo": {"one_repeat": ext["tails"]["endpoint"]["p"], "longer": longer["tails"]["endpoint"]["p"]},
        "small_overlapping_pool_controls": 96,
        "elapsed_seconds": perf_counter() - began,
    }
    write_receipt("exact_endpoint.json", results)
    print(json.dumps(results))


if __name__ == "__main__":
    main()
