"""Preserve suffix equality structure while testing held-out literal closings."""

import argparse
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import permutations, product
import json
from math import factorial, prod
from random import Random
from time import perf_counter

import replay
from screen import ARMS, HEADS, NULLS, RESULTS, SHORT_NAMES, TAILS, arm_counts, fields, plant, scan

SUFFIX_LENGTH = min(map(len, TAILS))
SEED = 835083
CASES = 12


def groups_by_count(suffix):
    groups = defaultdict(list)
    for glyph, count in sorted(Counter(suffix).items()):
        groups[count].append(glyph)
    return tuple(tuple(group) for group in groups.values())


def shuffle_shape(body, rng):
    suffix = body[-SUFFIX_LENGTH:]
    preceding = body[-SUFFIX_LENGTH - 1]
    first = suffix[0]
    rename = {}
    for group in groups_by_count(suffix):
        if first in group and preceding in group:
            assigned = rng.choice([glyph for glyph in group if glyph != preceding])
            rename[first] = assigned
            sources = [glyph for glyph in group if glyph != first]
            targets = [glyph for glyph in group if glyph != assigned]
        else:
            sources = group
            targets = list(group)
        rng.shuffle(targets)
        rename.update(zip(sources, targets))
    new_suffix = tuple(rename[glyph] for glyph in suffix)
    assert Counter(new_suffix) == Counter(suffix)
    assert new_suffix[0] != preceding
    assert replay.same_partition(suffix, new_suffix)
    return body[:-SUFFIX_LENGTH] + new_suffix


def enumerated_orders(body):
    """Enumerate the conditional orbit, independent of the random sampler."""
    suffix = body[-SUFFIX_LENGTH:]
    preceding = body[-SUFFIX_LENGTH - 1]
    groups = groups_by_count(suffix)
    labels = sum(groups, ())
    choices = [tuple(permutations(group)) for group in groups]
    for variant in product(*choices):
        rename = dict(zip(labels, sum(variant, ())))
        if rename[suffix[0]] != preceding:
            yield tuple(rename[glyph] for glyph in suffix)


def allowed_count(body):
    suffix = body[-SUFFIX_LENGTH:]
    preceding = body[-SUFFIX_LENGTH - 1]
    groups = groups_by_count(suffix)
    ways = prod(factorial(len(group)) for group in groups)
    first_group = next(group for group in groups if suffix[0] in group)
    if preceding in first_group:
        return ways - ways // len(first_group)
    return ways


def allowed_unknowns(body, text, head_chart):
    counts = Counter()
    forbidden = set(head_chart.values())
    predecessor = body[-len(text) : -SUFFIX_LENGTH]
    predicted = [(i, head_chart[c]) for i, c in enumerate(text) if c in head_chart]
    unknown = [i for i, c in enumerate(text) if c not in head_chart]
    assert len(unknown) == 1 and text[unknown[0]] == "U"
    total = 0
    for suffix in enumerated_orders(body):
        total += 1
        tail = predecessor + suffix
        if all(tail[i] == glyph for i, glyph in predicted) and tail[unknown[0]] not in forbidden:
            counts[tail[unknown[0]]] += 1
    assert total == allowed_count(body)
    return counts, total


def exact_tail(packet, outcomes):
    valid_placements = [
        placement
        for placement, (stage, _, _) in outcomes["matched"].items()
        if stage not in ("local_head", "shared_head")
    ]
    nonzero = []
    audit = []
    for arm, tails in ARMS.items():
        for start, i, j in valid_placements:
            head, _ = fields(packet, start, i, j, tails)
            head_chart = {c: glyph for text, glyphs in head for c, glyph in zip(text, glyphs)}
            left, n_left = allowed_unknowns(packet[i], tails[0], head_chart)
            right, n_right = allowed_unknowns(packet[j], tails[1], head_chart)
            count = sum(cardinality * right[glyph] for glyph, cardinality in left.items())
            audit.append(
                {
                    "placement": [start, SHORT_NAMES[i], SHORT_NAMES[j]],
                    "arm": arm,
                    "per_body_orders": [n_left, n_right],
                    "per_body_orders_matching_predictions_and_u_injectivity": [
                        sum(left.values()), sum(right.values())
                    ],
                    "consistent_order_pairs": count,
                }
            )
            if count:
                nonzero.append(Fraction(count, n_left * n_right))
    assert len(nonzero) <= 1, "Exact union would require accounting for multiple events"
    return sum(nonzero, Fraction(0, 1)), audit


def local_fields_fit(packet, placement):
    head, tail = fields(packet, *placement, TAILS)
    return all(
        replay.same_partition(h + t, a + b) for (h, a), (t, b) in zip(head, tail)
    )


def case(k, rng):
    start, i, j = 2 * (k % 2), k % 9, (k + 1 + k % 7) % 9
    placement = (start, i, j)
    seed = 834000 + k
    packet, chart = plant(seed, *placement)
    observed = scan(packet)
    assert arm_counts(observed) == [1, 0]
    assert observed["matched"][placement][0] == "witness"

    crossed, _ = plant(seed + 100, *placement, tails=TAILS[::-1])
    crossed_scan = scan(crossed)
    assert arm_counts(crossed_scan) == [0, 1]
    assert crossed_scan["crossed"][placement][0] == "witness"

    split_u = list(packet)
    changed = list(packet[j])
    position = len(changed) - len(TAILS[1]) + TAILS[1].index("U")
    changed[position] = next(glyph for glyph in range(83) if glyph not in chart.values())
    split_u[j] = tuple(changed)
    split_u_scan = scan(split_u)
    assert arm_counts(split_u_scan) == [0, 0]
    assert split_u_scan["matched"][placement][0] == "full_pair"
    assert local_fields_fit(split_u, placement)

    split_chart = list(packet)
    split_chart[j] = tuple((glyph + 1) % 83 for glyph in packet[j])
    split_chart_scan = scan(split_chart)
    assert arm_counts(split_chart_scan) == [0, 0]
    assert split_chart_scan["matched"][placement][0] == "shared_head"
    assert local_fields_fit(split_chart, placement)

    counts = [
        arm_counts(scan(tuple(shuffle_shape(body, rng) for body in packet)))
        for _ in range(NULLS)
    ]
    exceedances = sum(max(row) >= 1 for row in counts)
    p_value = (1 + exceedances) / (1 + NULLS)
    fraction, audit = exact_tail(packet, observed)
    return {
        "seed": seed,
        "placement": [start, SHORT_NAMES[i], SHORT_NAMES[j]],
        "matched_arm_counts": arm_counts(observed),
        "crossed_plant_arm_counts": arm_counts(crossed_scan),
        "split_u_stage": split_u_scan["matched"][placement][0],
        "split_chart_stage": split_chart_scan["matched"][placement][0],
        "null_arm_count_frequency": {str(key): value for key, value in Counter(map(tuple, counts)).items()},
        "null_exceedances": exceedances,
        "inclusive_monte_carlo_tail": p_value,
        "exact_tail": [fraction.numerator, fraction.denominator],
        "exact_tail_audit": audit,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="Run time recorded by date -u")
    args = parser.parse_args()
    clock = perf_counter()
    rng = Random(SEED)
    cases = [case(k, rng) for k in range(CASES)]
    result = {
        "run_started_utc": args.utc,
        "null_seed": SEED,
        "nulls_per_case": NULLS,
        "menu_placements_replayed": CASES * (4 + NULLS) * 2 * 144,
        "cases": cases,
        "passed_specificity_rule": all(row["inclusive_monte_carlo_tail"] <= 0.05 for row in cases),
        "elapsed_seconds": perf_counter() - clock,
    }
    (RESULTS / "closing_control.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}, indent=2))
    print("Exact tail ratios:", [row["exact_tail"] for row in cases])


if __name__ == "__main__":
    main()
