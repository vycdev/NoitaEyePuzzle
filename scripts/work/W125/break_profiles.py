"""Determine exactly which column orders can share a panel of break locations."""

from bisect import bisect_left
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import accumulate, permutations, product
import json
from math import factorial, prod
from pathlib import Path
import signal
from time import perf_counter

import competing_orders as competing
import rank_transfer as rank


NOTE_SECTION = "## Follow-up 3 as fixed before running"
PANELS = {
    "length_136": (136,),
    "original_lengths": rank.LENGTHS,
    "all_remainders": tuple(range(136, 144)),
}
STAGE_CAP = 180
RESULT = rank.RESULT.with_name("break_profiles.json")


def frozen():
    text = rank.NOTE.read_text(encoding="utf-8").split(NOTE_SECTION + "\n", 1)[1]
    return {
        "protocol": rank.digest_json(text.split("\n## ", 1)[0].strip()),
        "script": rank.pin(Path(__file__)),
        "competing": rank.pin(Path(competing.__file__)),
        "primary": rank.protocol_pins(),
    }


def breaks(tape, width):
    stride = width**2
    return tuple(i for i, diff in enumerate(rank.differences(tape)) if diff != stride)


def observe(lengths, orders):
    width = len(orders[0])
    return tuple(breaks(rank.literal_forward(length, orders), width) for length in lengths)


def required_heights(length, width, second, observed):
    heights = [(length + width - 1 - c) // width for c in second]
    ends = list(accumulate(heights))
    break_set = set(observed)
    if any(end - 1 not in break_set for end in ends[:-1]):
        return None
    per_column = []
    start = previous_index = 0
    for column, end in zip(second, ends):
        index = bisect_left(observed, end - 1, lo=previous_index)
        if index - previous_index != width - 1:
            return None
        per_column.append([column + width * (edge - start)
                           for edge in observed[previous_index:index]])
        previous_index = bisect_left(observed, end, lo=index)
        start = end
    bounds = [0]
    for column_indices in zip(*per_column):
        lo, hi = min(column_indices), max(column_indices)
        if hi - lo != width - 1:
            return None
        bounds.append(hi + 1)
    bounds.append(length)
    result = tuple(end - start for start, end in zip(bounds, bounds[1:]))
    return result if sorted(result) == sorted(heights) else None


def physical_intersection(length, second, observed):
    """Reconstruct first-pass cuts using physical middle indices and intervals."""
    columns = rank.literal_columns(range(length), second)
    edge_tags = []
    for column in columns:
        edge_tags.extend(zip(column, column[1:]))
        edge_tags.append(None)
    observed_set = set(observed)
    join_indices = {index for index, tag in enumerate(edge_tags[:-1]) if tag is None}
    if not join_indices <= observed_set:
        return None
    by_column = []
    start = 0
    for column in columns:
        end = start + len(column)
        by_column.append([edge_tags[edge] for edge in observed if start <= edge < end - 1])
        start = end
    if any(len(intervals) != len(second) - 1 for intervals in by_column):
        return None
    bounds = [0]
    for intervals in zip(*by_column):
        left = max(begin for begin, _ in intervals) + 1
        right = min(end for _, end in intervals)
        if left > right:
            return None
        assert left == right
        bounds.append(left)
    bounds.append(length)
    heights = tuple(end - start for start, end in zip(bounds, bounds[1:]))
    return heights if sorted(heights) == sorted(map(len, columns)) else None


@lru_cache(maxsize=256)
def second_candidates(length, width, observed):
    matches = []
    for second in permutations(range(width)):
        heights = required_heights(length, width, second, observed)
        if heights is not None:
            assert heights == physical_intersection(length, second, observed)
            matches.append((second, heights))
    return matches


def column_buckets(lengths, width):
    table = defaultdict(list)
    for column in range(width):
        heights = tuple((length + width - 1 - column) // width for length in lengths)
        table[heights].append(column)
    return table


def first_order_representative(required, buckets):
    positions = Counter()
    chosen = []
    for height_profile in required:
        chosen.append(buckets[height_profile][positions[height_profile]])
        positions[height_profile] += 1
    return chosen


def solve(lengths, observed, widths, replay=False):
    assert all(length >= max(widths)**2 for length in lengths)
    counts = dict.fromkeys(competing.KINDS, 0)
    witness = {}
    if all(len(row) == n - 1 for n, row in zip(lengths, observed)):
        counts["single"] = sum(factorial(width) for width in widths)
    second_survivors = 0
    for width in widths:
        if any(len(row) != width**2 - 1 for row in observed):
            continue
        buckets = column_buckets(lengths, width)
        multiplicities = {profile: len(columns) for profile, columns in buckets.items()}
        assignment_count = prod(factorial(size) for size in multiplicities.values())
        anchor_index = lengths.index(136) if 136 in lengths else 0
        for second, base in second_candidates(lengths[anchor_index], width, observed[anchor_index]):
            per_length = []
            for index, (length, tape) in enumerate(zip(lengths, observed)):
                heights = base if index == anchor_index else required_heights(length, width, second, tape)
                if heights is None:
                    break
                if replay:
                    assert heights == physical_intersection(length, second, tape)
                per_length.append(heights)
            if len(per_length) != len(lengths):
                continue
            required = tuple(zip(*per_length))
            if Counter(required) != multiplicities:
                continue
            second_survivors += 1
            first = first_order_representative(required, buckets)
            if replay:
                assert observe(lengths, (first, second)) == observed
            reused = all(column in buckets[profile] for column, profile in zip(second, required))
            counts["reused"] += reused
            counts["distinct"] += assignment_count - reused
            if reused and "reused" not in witness:
                witness["reused"] = (second, second)
            if assignment_count > reused and "distinct" not in witness:
                if tuple(first) == second:
                    slots = defaultdict(list)
                    for slot, profile in enumerate(required):
                        slots[profile].append(slot)
                    left, right = next(occurrences[:2] for occurrences in slots.values()
                                       if len(occurrences) >= 2)
                    first[left], first[right] = first[right], first[left]
                witness["distinct"] = (first, second)
    return counts, witness, second_survivors


def tiny_oracle():
    summaries = {}
    for width in (2, 3, 4):
        orders = list(permutations(range(width)))
        models = [(order,) for order in orders] + list(product(orders, repeat=2))
        lengths = tuple(range(width**2, width**2 + width))
        for panel in (lengths[:1], lengths):
            literal = defaultdict(Counter)
            for model in models:
                signature = observe(panel, model)
                kind = competing.model_kind(model)
                assert all(len(row) == (length - 1 if kind == "single" else width**2 - 1)
                           for length, row in zip(panel, signature))
                literal[signature][kind] += 1
            for signature, counts in literal.items():
                checked, _, _ = solve(panel, signature, (width,), replay=True)
                assert checked == {kind: counts[kind] for kind in competing.KINDS}
            summaries[f"{width}_{len(panel)}"] = {"models": len(models), "signatures": len(literal)}
    return summaries


def check_witness(lengths, observed, model, target):
    assert observe(lengths, model) == observed
    unequal = []
    for length in lengths:
        forward = rank.literal_forward(length, model)
        inverse = rank.literal_inverse(length, model)
        assert rank.arithmetic_maps(length, model) == (forward, inverse)
        assert [inverse[source] for source in forward] == list(range(length))
        actual = rank.literal_forward(length, target)
        unequal.append(sum(a != b for a, b in zip(forward, actual)))
    return unequal


def run():
    competing_receipt = rank.read(competing.RESULT)
    assert competing_receipt["pins"] == competing.frozen()
    assert competing_receipt["seal"]["predictions"] == rank.pin(competing.PREDICTIONS)
    oracle = tiny_oracle()
    cases = []
    for case in competing_receipt["cases"]:
        actual = case["actual_orders"]
        width = len(actual[0])
        scores = {}
        for name, lengths in PANELS.items():
            observed = observe(lengths, actual)
            found, witness, second_count = solve(lengths, observed, rank.WIDTHS, replay=True)
            assert found[case["generating_class"]] >= 1
            class_lower_bound = 0
            if len(actual) == 2:
                class_lower_bound = prod(factorial(len(cols))
                                         for cols in column_buckets(lengths, width).values())
            anchor_compatible = Counter(competing.model_kind(model) for model in case["matches"]
                                        if observe(lengths, model) == observed)
            assert all(found[kind] >= anchor_compatible[kind] for kind in competing.KINDS)
            scores[name] = {
                "counts": found,
                "second_orders": second_count,
                "fixed_second_multiplicity": class_lower_bound,
                "anchor_compatible": dict(anchor_compatible),
                "distinct_witness": witness.get("distinct"),
            }
            if "distinct" in witness:
                scores[name]["witness_rank_differences"] = check_witness(
                    lengths, observed, witness["distinct"], actual
                )
        cases.append({"id": case["id"], "width": width, "panels": scores})

    totals = {}
    for name in PANELS:
        totals[name] = {}
        for arm in (*rank.ARMS, "near"):
            subset = [row["panels"][name] for row in cases
                      if row["id"].startswith("N" if arm == "near" else arm + "_")]
            assert len(subset) == 16
            totals[name][arm] = {
                "reused_possible": sum(row["counts"]["reused"] > 0 for row in subset),
                "distinct_possible": sum(row["counts"]["distinct"] > 0 for row in subset),
                "both_possible": sum(row["counts"]["distinct"] > 0 and row["counts"]["reused"] > 0
                                     for row in subset),
                "both_after_anchors": sum(row["anchor_compatible"].get("distinct", 0) > 0
                                          and row["anchor_compatible"].get("reused", 0) > 0
                                          for row in subset),
            }
    rank.write(RESULT, {"panels": PANELS, "oracle": oracle, "counts": totals, "cases": cases,
                        "pins": frozen(), "competing_receipt": rank.pin(competing.RESULT)})
    print(json.dumps(totals))


if __name__ == "__main__":
    signal.alarm(STAGE_CAP)
    started = perf_counter()
    run()
    print(f"break profiles: {perf_counter() - started:.6f} seconds")
    signal.alarm(0)
