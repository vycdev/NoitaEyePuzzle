"""Reproduce the two historical coordinate sets and bound the display score."""

import itertools
import json

from compare import (
    EXPECTED, NAMES, count_windows, explain_families, layout, load_inputs,
    ordered_values, physical_families, select, viewer_totals, write_json,
)
from recipe import column_hits, relation_windows, render_relation, report, transcript_display
from reversal import scan, tracks


def historical_coordinates(panels, values, streams):
    results = {}
    for arm in EXPECTED:
        paths = streams[arm]
        rows = ordered_values(values, paths)
        candidates = count_windows(rows, (0,) * len(rows)).candidates
        families = physical_families(paths, select(candidates, rows, True))
        checked = explain_families(panels, paths, families, families.keys())
        results[arm] = {
            "paths": [
                {"panel": NAMES[path.panel], "framed_indices": path.indices,
                 "eye_coordinates": [panels[path.panel]["trigrams"][i]["coordinates"]
                                     for i in path.indices]}
                for path in paths
            ],
            "families_replayed": checked,
        }
    return results


def row_local_tallies(panels, values):
    layouts = tracks(panels, values, "parity")
    tallies = []
    for swap, rev_d, rev_u in itertools.product((False, True), repeat=3):
        rows = []
        for d, u in layouts:
            row = []
            for left, right in zip(d, u):
                first = left[::-1] if rev_d else left
                second = right[::-1] if rev_u else right
                row.extend(second + first if swap else first + second)
            rows.append(tuple(row))
        _, tally = scan(tuple(rows))
        column_count = column_hits(rows)["pairwise_matches"]
        counts = tally["multiplicity"]
        tallies.append({"swap_orientations": swap, "reverse_D": rev_d, "reverse_U": rev_u,
                        "tally": tally, "pairwise_columns": column_count,
                        "matches_reported_totals": tally["totals"] == EXPECTED["A18"],
                        "exactly_two_triplets_and_no_larger_families": (
                            counts.get(3) == 2 and max(counts) == 3)})
    return tallies


def score_bound(rows):
    candidates = render_relation(relation_windows(rows, 40))
    all_families = transcript_display(candidates, 40, 1)
    scored_families = transcript_display(candidates, 40, "two_links")
    tally = report(rows, all_families)
    assert tally["totals"][2] == viewer_totals(scored_families, candidates, rows)[2]
    return {"upper_bound": tally, "positive_score_families": len(scored_families),
            "target_score": EXPECTED["A18"][2],
            "below_target": float(tally["totals"][2]) < float(EXPECTED["A18"][2])}


def main():
    panels, values, _, alternate, _ = load_inputs()
    streams = layout(values, alternate)
    rows = ordered_values(values, streams["A18"])
    write_json("historical_coordinates.json", historical_coordinates(panels, values, streams))
    result = {"row_local": row_local_tallies(panels, values), "score": score_bound(rows)}
    write_json("score_bound.json", result)
    print(json.dumps(result, sort_keys=True))


if __name__ == "__main__":
    main()
