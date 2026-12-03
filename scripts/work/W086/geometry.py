"""W086 tests of a physical closing row and the minimum possible trailer."""

import json
from collections import defaultdict
from fractions import Fraction
from itertools import groupby
from time import perf_counter

from terminal import NAMES, count_polynomial, load_csv, probability, synthetic, write_result


def closing_row(panels):
    details = []
    for name in NAMES:
        pairs = [list(group) for _, group in groupby(panels[name], lambda cell: cell.pair)]
        final = pairs[-1]
        width = len(final)
        pattern = [cell.orientation for cell in final]
        pool = []
        for pair in pairs:
            if pair[0].index <= 24 or len(pair) < width:
                continue
            prefix = pair[:width]
            if [cell.orientation for cell in prefix] == pattern:
                pool.append({"row_pair": pair[0].pair, "start": prefix[0].index,
                             "members": [[cell.index, cell.digits] for cell in prefix if cell.uniform]})
        assert pool[-1]["start"] == final[0].index
        details.append({"panel": name, "final_pair_width": width, "final_pair_start": final[0].index,
                        "marker_count": sum(bool(row["members"]) for row in pool),
                        "pool_size": len(pool), "pool": pool})
    hits = sum(bool(panel["pool"][-1]["members"]) for panel in details)
    coefficients, denominator = count_polynomial([(p["marker_count"], p["pool_size"]) for p in details])
    numerator = sum(coefficients[hits:])
    return {"panels": details, "observed_hits": hits, "exact_upper_tail": probability(numerator, denominator),
            "expected_hits": sum(p["marker_count"] / p["pool_size"] for p in details),
            "null_coefficients": coefficients,
            "clears_exploratory_bar": hits >= 4 and Fraction(numerator, denominator) <= Fraction(1, 160)}


def minimum_trailer(panels):
    candidates = defaultdict(list)
    nearest = {}
    max_offset = max(len(cells) - 26 for cells in panels.values())
    for name in NAMES:
        nearest[name] = None
        cells = panels[name]
        for offset, cell in enumerate(reversed(cells[25:])):
            if cell.uniform:
                marker = {"offset": offset, "index": cell.index, "digits": cell.digits}
                candidates[offset].append(name)
                if nearest[name] is None:
                    nearest[name] = marker
    ordered_distances = sorted(member["offset"] for member in nearest.values() if member is not None)
    counts = [len(candidates[offset]) for offset in range(max_offset + 1)]
    max_hits = max(counts)
    return {"nearest": nearest, "independent_first_four": ordered_distances[3] if len(ordered_distances) >= 4 else None,
            "independent_all_nine": ordered_distances[-1] if len(ordered_distances) == 9 else None,
            "shared_offset_menu_size": max_offset + 1, "shared_counts": counts,
            "shared_maximum_hits": max_hits,
            "shared_offsets_at_maximum": [offset for offset, hits in enumerate(counts) if hits == max_hits],
            "shared_four_or_more": {offset: names for offset, names in candidates.items() if len(names) >= 4}}


def main():
    start = perf_counter()
    uniform = (0, 31, 62, 93, 124, 0, 31, 62, 93)
    plant = closing_row(synthetic((0,) * 9, uniform))
    middle = closing_row(synthetic((12,) * 9, uniform))
    assert plant["observed_hits"] == 9 and plant["clears_exploratory_bar"]
    assert middle["observed_hits"] == 0 and not middle["clears_exploratory_bar"]
    assert plant["null_coefficients"] == middle["null_coefficients"]
    variable = minimum_trailer(synthetic((1, 2, 4, 7)))
    fixed = minimum_trailer(synthetic((12,) * 4))
    assert variable["independent_first_four"] == 7 and variable["shared_maximum_hits"] == 1
    assert fixed["independent_first_four"] == 12 and list(fixed["shared_four_or_more"]) == [12]
    panels = load_csv()
    row_result = closing_row(panels)
    trailer_result = minimum_trailer(panels)
    write_result("geometry.json", {"closing_row": row_result, "tail_feasibility": trailer_result,
                                    "row_controls": {"terminal": plant, "middle": middle},
                                    "feasibility_controls": {"staggered": variable, "common_distance_12": fixed},
                                    "elapsed_seconds": perf_counter() - start})
    print(json.dumps({"row_hits": row_result["observed_hits"], "row_tail": row_result["exact_upper_tail"],
                      "tail_feasibility": {key: value for key, value in trailer_result.items()
                                           if key not in ("nearest", "shared_counts")}}))


if __name__ == "__main__":
    main()
