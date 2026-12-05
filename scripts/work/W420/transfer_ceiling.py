"""Necessary source-free transfer counts for a literal common wheel increment."""

import json
from itertools import combinations
from time import perf_counter

from replay import OUT, P, PANELS, STARTS, physical_bodies


def transfer_report(bodies):
    trials = []
    e1 = bodies["east1"]
    for start in STARTS:
        for length in (13, 17, 19):
            targets = range(start, start + length)
            by_panel = {}
            for panel in PANELS[1:]:
                wire = bodies[panel]
                matches = [(wire[t] - wire[t - 1] - e1[t] + e1[t - 1]) % P == 0 for t in targets]
                offsets = [(wire[t] - e1[t]) % P for t in range(start - 1, start + length)]
                assert matches == [u == v for u, v in zip(offsets, offsets[1:])]
                by_panel[panel] = {"matches": sum(matches),
                                   "mismatch_positions": [t for t, hit in zip(targets, matches) if not hit],
                                   "cumulative_matches": sum(u == offsets[0] for u in offsets[1:])}
            pairs = []
            for left, right in combinations(PANELS[1:], 2):
                left_edges = {(bodies[left][t - 1], bodies[left][t]) for t in targets}
                right_edges = {(bodies[right][t - 1], bodies[right][t]) for t in targets}
                pairs.append({"panels": [left, right], "distinct_directed_pairs": len(left_edges | right_edges),
                              "shared_directed_pairs": len(left_edges & right_edges),
                              "whole_window_mismatches": sum(length - by_panel[p]["matches"] for p in (left, right))})
            second = sorted(record["matches"] for record in by_panel.values())[1]
            trials.append({"body_start": start, "length": length, "holdouts": by_panel, "second_transfer": second,
                           "two_panel_minimum_mismatches": min(p["whole_window_mismatches"] for p in pairs),
                           "panel_pairs": pairs})
    return trials


def main():
    started = perf_counter()
    bodies, _ = physical_bodies()
    rows = transfer_report(bodies)
    receipt = {"rows": rows, "eligible_by_source_free_ceilings": sum(r["second_transfer"] >= 12 for r in rows),
               "seconds": perf_counter() - started}
    (OUT / "transfer_ceiling.json").write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({"settings": len(rows), "eligible": receipt["eligible_by_source_free_ceilings"],
                      "second_transfer": [r["second_transfer"] for r in rows], "seconds": receipt["seconds"]}))


if __name__ == "__main__":
    main()
