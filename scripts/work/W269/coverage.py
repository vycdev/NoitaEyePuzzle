"""Probe the masked panels' exposure floor and a one-row process change."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from time import perf_counter

import numpy as np

from matched import match_edges
from peer_gap import compare, physical_strata, shuffle_strata
from process_power import draw_plant
from screen import (
    ALPHABET, CACHE, Layout, NAMES, REFERENCES, RESULTS,
    digest, load, name_of, score, seeded, starts, write_json,
)


COHORTS = (("step_50", .50, False, 216), ("step_100", 1., False, 216),
           ("common", 0., False, 72), ("alternative_source", 0., True, 72),
           ("local_row", 1., False, 96))
FLOORS = (13, 20)


def capacity(layouts: list[Layout]) -> dict:
    receipt = {}
    for name, panel in zip(NAMES, layouts):
        row_counts = []
        matched_pairs = []
        witness = []
        destinations = panel.edges[0][:, 1]
        for row in panel.rows:
            keep = row[~panel.masked[row]]
            rest = row[panel.masked[row]]
            order = np.concatenate((keep, rest))
            assert np.array_equal(np.sort(order), row)
            row_counts.append(len(keep))
            matched_pairs.append(int(np.count_nonzero(np.isin(destinations, row))))
            witness.append(order.tolist())
            achieved = np.count_nonzero(~(panel.masked[order[:-1]] | panel.masked[order[1:]]))
            assert achieved == max(0, len(keep) - 1)
        ceiling = sum(max(0, n - 1) for n in row_counts)
        receipt[name] = {"unmasked_per_row": row_counts, "matched_pairs_per_row": matched_pairs,
                         "any_within_row_traversal_ceiling": ceiling,
                         "matched_pairs": sum(matched_pairs),
                         "without_largest_row": sum(matched_pairs) - max(matched_pairs),
                         "attaining_traversal": witness}
        assert sum(matched_pairs) <= ceiling
    return receipt


def summarize(records: list[dict]) -> dict:
    summary = {}
    for floor in FLOORS:
        table = {p: Counter(n=0, calls=0, wrong_calls=0, target_calls=0, no_agreement=0,
                            target_worst=0) for p in NAMES}
        for line in records:
            hit = line["comparisons"][str(floor)]
            allowed = hit["winner"] is not None
            correct = hit["winner"] == line["target"]
            flagged = allowed and hit["hits"]["gap"] <= 9
            table[line["target"]].update(
                n=1, calls=flagged, wrong_calls=flagged and not correct,
                target_calls=flagged and correct, no_agreement=not allowed, target_worst=correct)
        totals = {k: sum(row[k] for row in table.values()) for k in next(iter(table.values()))}
        summary[str(floor)] = {"overall": totals,
                               "by_target": {p: dict(row) for p, row in table.items()}}
    return summary


def run(cohort: int) -> None:
    start = perf_counter()
    name, q, restricted, cases = COHORTS[cohort]
    _, layouts = match_edges(load())
    groups = [physical_strata(layout) for layout in layouts]
    limits = capacity(layouts)
    largest_rows = [int(np.argmax(limits[p]["matched_pairs_per_row"])) for p in NAMES]
    possible = [i for i, p in enumerate(NAMES)
                if name != "local_row" or limits[p]["matched_pairs"] >= 20]
    assert len(possible) == (6 if name == "local_row" else 9)
    targets = starts(possible, cohort, cases, stream=40)
    CACHE.mkdir(parents=True, exist_ok=True)
    pack_path = CACHE / f"coverage_{name}_packets.npy"
    score_path = CACHE / f"coverage_{name}_scores.npy"
    width = sum(len(panel.body) for panel in layouts)
    packets = np.lib.format.open_memmap(
        pack_path, "w+", dtype=np.uint8, shape=(cases, REFERENCES + 1, width))
    measures = np.lib.format.open_memmap(
        score_path, "w+", dtype=float, shape=(cases, REFERENCES + 1, 2, len(NAMES), 2))
    case_records = []
    attempts = 0
    worst_draw = 0
    cap = None
    for case, target in enumerate(targets):
        if perf_counter() - start > 900:
            cap = "cohort wall cap"
            break
        chart = seeded(41, cohort, case).permutation(ALPHABET).astype(np.uint8)
        cycles = (chart[:41], chart[41:])
        changed_row = largest_rows[target] if name == "local_row" else None
        sites = []
        batches = []
        try:
            for p, (layout, strata) in enumerate(zip(layouts, groups)):
                word, starts_seen = draw_plant(layout, cycles, seeded(42, cohort, case, p),
                                               q if p == target else 0., restricted and p == target,
                                               changed_row if p == target else None)
                sites.append(starts_seen)
                batch, used, worst = shuffle_strata(word, strata, seeded(43, cohort, case, p))
                attempts += used
                worst_draw = max(worst_draw, worst)
                batches.append(batch)
        except RuntimeError as error:
            cap = str(error)
            break
        packets[case] = np.concatenate(batches, axis=1)
        values, counts = score(batches, layouts)
        measures[case] = values
        case_records.append({
            "case": case, "target": name_of(target), "chart": chart.tolist(), "sites": sites,
            "changed_row": changed_row,
            "comparisons": {str(floor): compare(values, counts, floor) for floor in FLOORS},
        })
    packets.flush()
    measures.flush()
    receipt = {
        "cohort": name, "q": q, "alternative_source": restricted, "case_records": case_records,
        "capacity": limits, "summary": summarize(case_records), "completed": len(case_records),
        "cap": cap, "attempts": attempts, "longest_draw": worst_draw,
        "bulk": {path.name: {"bytes": path.stat().st_size, "sha256": digest(path)}
                 for path in (pack_path, score_path)},
        "seconds": perf_counter() - start,
    }
    write_json(RESULTS / f"coverage_{name}.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("cohort", "completed", "summary", "cap",
                                                   "attempts", "seconds")}, sort_keys=True),
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohorts", nargs="+", type=int, choices=range(len(COHORTS)))
    args = parser.parse_args()
    for cohort in args.cohorts:
        run(cohort)
