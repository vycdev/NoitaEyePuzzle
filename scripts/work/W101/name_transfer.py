#!/usr/bin/env python3
"""Calibrate the one letter that the second Genoese head alone can predict."""

import json
import math
import time
from collections import Counter
from itertools import product

from crib_screen import BODY_NAMES, LITERALS, ROOT, STARTS, make_plant, normalize, run_checked, scan, summarize, window
from word_seams import signature

RESULT = ROOT / "results/work/W101/name_transfer.json"


def count_combinations(allowed_sets, correct):
    """Independent count from the available options at each site."""
    totals = [1]
    for options in allowed_sets:
        counts = [0] * (len(totals) + 1)
        for successes, ways in enumerate(totals):
            hits = sum(option == correct for option in options)
            counts[successes] += ways * (len(options) - hits)
            counts[successes + 1] += ways * hits
        totals = counts
    return totals


def run_case(fields, case):
    seed = 1014200 + case
    third_count = (2, 4, 8)[case % 3]
    rotation = case % len(BODY_NAMES)
    rotated = BODY_NAMES[rotation:] + BODY_NAMES[:rotation]
    third_labels = set(rotated[:third_count])
    placements = tuple((int(body not in third_labels), STARTS[(case + i) % len(STARTS)], body)
                       for i, body in enumerate(BODY_NAMES))
    third = [placement for placement in placements if placement[0] == 0]
    first = [placement for placement in placements if placement[0] == 1]
    packet, chart, _ = make_plant(fields, seed, placements)
    rows, pairs = run_checked(packet, fields)
    assert {key for key, row in rows.items() if row["stage"] == "candidate"} == set(placements)
    assert len(pairs) == 36 and all("map" in row for row in pairs.values())
    expected = Counter("same_pairs" if left[0] == right[0] else "mixed_pairs" for left, right in pairs)
    training = [set(head) for head, _ in fields]
    assert set(fields[0][1]) - training[0] == {"B"} and "B" in training[1]
    assert fields[0][1].count("B") == 1 and set(fields[1][1]) <= training[1]
    offset = len(fields[0][0]) + fields[0][1].index("B")
    first_b = fields[1][0].index("B")
    b_glyphs_from_heads = {packet[body][start + first_b] for _, start, body in first}
    assert b_glyphs_from_heads == {chart["B"]}
    choices = sorted(set(range(83)) - {chart[letter] for letter in training[0]})
    assert len(choices) == 69 and chart["B"] in choices

    def replace_one(placement, glyph):
        _, start, body = placement
        cells = packet[body]
        where = start + offset
        return cells[:where] + (glyph,) + cells[where + 1:]

    common_counts = []
    for glyph in choices:
        changed = dict(packet)
        changed.update({placement[2]: replace_one(placement, glyph) for placement in third})
        changed_rows, changed_pairs = scan(changed, fields)
        assert {k for k, row in changed_rows.items() if row["stage"] == "candidate"} == set(placements)
        assert len(changed_pairs) == 36
        assert all(len(changed_rows[placement]["predictions"]) == 7 for placement in third)
        counts = summarize(changed_rows, changed_pairs)
        assert counts["same_pairs"] == expected["same_pairs"]
        assert counts["mixed_pairs"] == expected["mixed_pairs"] * (glyph == chart["B"])
        common_counts.append([glyph, counts["same_pairs"], counts["mixed_pairs"]])

    successful = {placement: [] for placement in third}
    mixed_checks = 0
    for a, b in product(third, first):
        _, _, second = window(packet, fields, b)
        second_glyphs = tuple(cell[3] for cell in second)
        literal_a, literal_b = ("".join(fields[placement[0]]) for placement in (a, b))
        joined_shape = signature(literal_a + literal_b)
        for glyph in choices:
            modified = replace_one(a, glyph)
            _, start, _ = a
            first_glyphs = modified[start:start + len(literal_a)]
            assert signature(literal_a) == signature(first_glyphs)
            consistent = signature(first_glyphs + second_glyphs) == joined_shape
            assert consistent == (first_glyphs[offset] == second_glyphs[first_b])
            successful[a].extend([glyph] if consistent else [])
            mixed_checks += 1
    assert all(selected == [chart["B"]] * len(first) for selected in successful.values())

    denominator = len(choices) ** third_count
    count_by_hits = [math.comb(third_count, hits) * 68 ** (third_count - hits)
                     for hits in range(third_count + 1)]
    assert count_by_hits == count_combinations([choices] * third_count, chart["B"])
    assert sum(count_by_hits) == denominator
    probabilities = {"any_shared_choice": [1, len(choices)], "any_independent_choice": [sum(count_by_hits[1:]), denominator],
                     "two_independent_choices": [sum(count_by_hits[2:]), denominator],
                     "all_independent_choices": [count_by_hits[-1], denominator]}
    return {"seed": seed, "placements": placements, "supplied_b": chart["B"], "third_count": third_count,
            "shared_option_counts_glyph_same_mixed": common_counts, "conditional_probabilities": probabilities,
            "count_by_hits": count_by_hits, "mixed_checks": mixed_checks}


def main():
    begin = time.perf_counter()
    fields = tuple(normalize(parts) for parts in LITERALS)
    results = [run_case(fields, case) for case in range(12)]
    receipt = {"cases": results, "seconds": time.perf_counter() - begin}
    RESULT.write_text(json.dumps(receipt, separators=(",", ":")) + "\n", encoding="utf-8")
    print(json.dumps({"cases": len(results), "mixed_checks": sum(row["mixed_checks"] for row in results),
                      "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
