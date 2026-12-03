"""Follow-up E. Bound chart perturbations via physical label support."""

import itertools
import math
import random
import time
from collections import defaultdict

from parity_replay import directed_jump, from_physical_rows
from robust import CAP, four_jump_body, group_by_pair, recipes, relations
from wheel import RESULTS, charts, read_csv, unpack_ranks, write_json


QUANTA = 8
ORDERS = 128


def supports(rows, bodies):
    representatives = {}
    counts = 0
    for cycle in itertools.islice(recipes(group_by_pair(rows)), CAP + 1):
        counts += 1
        if counts > CAP:
            break
        labels = set()
        for index in cycle:
            body, jump, _, _, _ = rows[index]
            labels.update(bodies[body][jump:jump + 3])
        representatives.setdefault(tuple(sorted(labels)), cycle)
    return representatives, min(counts, CAP), counts > CAP


def certificate_pack(representatives, size, seed, orders):
    buckets = defaultdict(list)
    for support in representatives:
        buckets[len(support)].append(support)
    rng = random.Random(seed)
    best = {"disjoint": {}, "fractional": {}, "unit_per_support": {}}

    def spend(order, limit, increment, repeat):
        left = [QUANTA] * size
        weights = {}
        active = order
        for _ in range(repeat):
            survivors = []
            for labels in active:
                weight = weights.get(labels, 0)
                units = min(increment, limit - weight, min(left[label] for label in labels))
                if units:
                    weights[labels] = weight + units
                    for label in labels:
                        left[label] -= units
                    if weight + units < limit and all(left[label] for label in labels):
                        survivors.append(labels)
            if not survivors:
                break
            active = survivors
        return weights

    for attempt in range(orders):
        for bucket in buckets.values():
            if attempt:
                rng.shuffle(bucket)
        order = [labels for size in sorted(buckets) for labels in buckets[size]]
        candidates = {
            "disjoint": spend(order, QUANTA, QUANTA, 1),
            "fractional": spend(order, QUANTA, 1, QUANTA),
            "unit_per_support": spend(order, 1, 1, 1),
        }
        for kind, proposed in candidates.items():
            if sum(proposed.values()) > sum(best[kind].values()):
                best[kind] = proposed
    if sum(best["disjoint"].values()) > sum(best["fractional"].values()):
        best["fractional"] = best["disjoint"]
    return best


def physical_cycle(positions, bodies, chart):
    all_glyphs = set()
    lhs = set()
    rhs = 0
    for b, j in positions:
        x, y, z = bodies[b][j:j + 3]
        all_glyphs.update((x, y, z))
        d1, s1 = directed_jump(chart, x, y)
        d2, s2 = directed_jump(chart, y, z)
        lhs.symmetric_difference_update({("A", d1), ("B", d2)})
        rhs ^= s1 ^ s2
    assert not lhs and rhs == 1
    return tuple(sorted(all_glyphs))


def release(bodies, chart, seed, orders, check_affine=False):
    traces = unpack_ranks(bodies, chart)
    rows = relations(traces)
    candidates, recipe_count, capped = supports(rows, bodies)
    packs = certificate_pack(candidates, len(chart), seed, orders)
    report = {"recipes": recipe_count, "distinct_support": len(candidates), "recipe_cap": capped}
    checked = {}
    for kind, weights in packs.items():
        usage = defaultdict(int)
        evidence = []
        for support, weight in weights.items():
            locations = tuple((rows[idx].body, rows[idx].jump) for idx in candidates[support])
            assert physical_cycle(locations, bodies, chart) == support
            checked[locations] = support
            for glyph in support:
                usage[glyph] += weight
            evidence.append({"glyphs": support, "units": weight, "body_jump_pairs": locations})
        assert all(weight <= QUANTA for weight in usage.values())
        units = sum(weights.values())
        report[kind] = {"bound": math.ceil(units / QUANTA), "units": units, "evidence": evidence}
    if check_affine:
        comparisons = 0
        for scale in range(1, len(chart)):
            affine = [None] * len(chart)
            for x, glyph in enumerate(chart):
                affine[(scale * x + scale) % len(chart)] = glyph
            affine = tuple(affine)
            for locations, support in checked.items():
                assert physical_cycle(locations, bodies, affine) == support
                comparisons += 1
        report["affine_replays"] = comparisons
    return report


def literal_valid(body, chart):
    half = len(chart) // 2
    coords = {label: n for n, label in enumerate(chart)}
    signed = []
    for left, right in zip(body, body[1:]):
        p = (coords[right] - coords[left]) % len(chart)
        signed.append((p, 0) if p <= half else (len(chart) - p, 1))
    for bits in itertools.product((0, 1), repeat=2 * half + 1):
        carry = bits[-1]
        for distance, expected in signed:
            if bits[distance - 1] ^ carry != expected:
                break
            carry ^= bits[half + distance - 1]
        else:
            return True
    return False


def tiny():
    output = {}
    for size in (3, 5):
        original = tuple(range(size))
        all_charts = tuple(itertools.permutations(original))
        tested = feasible = 0
        peak = 0
        for body in four_jump_body(size):
            report = release([body], original, 0, 1)
            lower = max(report[kind]["bound"] for kind in ("disjoint", "fractional", "unit_per_support"))
            costs = [
                sum(a != b for a, b in zip(original, chart))
                for chart in all_charts if literal_valid(body, chart)
            ]
            if costs:
                feasible += 1
                assert lower <= min(costs)
            tested += 1
            peak = max(peak, lower)
        output[size] = {"paths": tested, "charts_each": len(all_charts), "some_chart_works": feasible,
                        "peak_lower_bound": peak}
    return output


def main():
    start = time.perf_counter()
    calibration = tiny()
    bodies = from_physical_rows()
    assert bodies == read_csv()
    output = {}
    for index, (name, chart) in enumerate(charts().items()):
        result = release(bodies, chart, 20261203165 + index, ORDERS, check_affine=True)
        output[name] = result
    receipt = {"tiny": calibration, "eye": output, "seconds": round(time.perf_counter() - start, 6)}
    path = RESULTS / "chart_bounds.json"
    write_json(path, receipt)
    print(f"Chart label supports verified in {receipt['seconds']} s")


if __name__ == "__main__":
    main()
