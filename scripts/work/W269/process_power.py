"""Measure transport of the matched-successor screen to stochastic process changes."""
from __future__ import annotations

import argparse
from collections import Counter
import json
from math import sqrt
from time import perf_counter

import numpy as np

from matched import match_edges
from peer_gap import compare, physical_strata, shuffle_strata
from screen import (
    ALPHABET, CACHE, Layout, NAMES, PROPOSALS, REFERENCES, RESULTS,
    digest, load, name_of, score, seeded, starts, write_json,
)


COHORTS = (("common", 0., False), ("step_25", .25, False), ("step_50", .50, False),
           ("step_100", 1., False), ("alternative_source", 0., True))
CASES = 96
NULLS = ("row_orientation", "supplied_law")


def offsets(rng: np.random.Generator, rows: int, length: int, changed: float = 0.) -> np.ndarray:
    steps = 1 + np.greater_equal(rng.random((rows, length - 1)), .75)
    if changed:
        steps = steps + 4 * (rng.random(steps.shape) < changed)
    return np.column_stack((np.zeros(rows, dtype=int), steps.cumsum(axis=1)))


def draw_plant(layout: Layout, cycles: tuple[np.ndarray, ...], rng: np.random.Generator,
               q: float, restricted: bool, changed_row: int | None = None
               ) -> tuple[np.ndarray, list[int]]:
    body = np.empty(len(layout.body), dtype=np.uint8)
    chart = np.concatenate(cycles)
    starts_seen = []
    for row_number, row in enumerate(layout.rows):
        for _ in range(PROPOSALS):
            start = int(rng.integers(len(cycles[0]) if restricted else ALPHABET))
            if row[0] == 0 or chart[start] != body[row[0] - 1]:
                break
        else:
            raise RuntimeError("plant row-start cap")
        starts_seen.append(start)
        cycle, pos = (cycles[0], start) if start < 41 else (cycles[1], start - 41)
        dose = q if changed_row is None or changed_row == row_number else 0.
        row_offsets = offsets(rng, 1, len(row), dose)[0]
        body[row] = cycle[(pos + row_offsets) % len(cycle)]
    return body, starts_seen


def supplied_law(layout: Layout, observed: np.ndarray, cycles: tuple[np.ndarray, ...],
                 row_cycles: list[int], rng: np.random.Generator
                 ) -> tuple[np.ndarray, int, int]:
    """Independently draw origins and common steps, then reject illegal joins."""
    results = np.empty((REFERENCES + 1, len(observed)), dtype=np.uint8)
    results[0] = observed
    pending = np.arange(1, len(results))
    proposals = 0
    for attempt in range(1, PROPOSALS + 1):
        n = len(pending)
        proposals += n
        batch = np.empty((n, len(observed)), dtype=np.uint8)
        for indices, side in zip(layout.rows, row_cycles, strict=True):
            cycle = cycles[side]
            origins = rng.integers(len(cycle), size=(n, 1))
            batch[:, indices] = cycle[(origins + offsets(rng, n, len(indices))) % len(cycle)]
        valid = np.all(batch[:, 1:] != batch[:, :-1], axis=1)
        results[pending[valid]] = batch[valid]
        pending = pending[~valid]
        if not len(pending):
            return results, proposals, attempt
    raise RuntimeError("supplied-law proposal cap")


def wilson(hits: int, limit: int) -> list[float]:
    z = 1.959963984540054
    p = hits / limit
    adjusted = 1 + z * z / limit
    center = (p + z * z / (2 * limit)) / adjusted
    delta = z * sqrt(p * (1 - p) / limit + z * z / (4 * limit * limit)) / adjusted
    return [max(0., center - delta), min(1., center + delta)]


def summarize(records: list[dict]) -> dict:
    summary = {}
    for reference in NULLS:
        tables = {name: Counter(n=0, same_worst=0, target_worst=0, calls=0, target_calls=0)
                  for name in NAMES}
        for record in records:
            counts = tables[record["target"]]
            result = record[reference]
            targeted = result["winner"] == record["target"]
            flagged = result["hits"]["gap"] is not None and result["hits"]["gap"] <= 9
            counts.update({"n": 1, "same_worst": result["winner"] is not None,
                           "target_worst": targeted, "calls": flagged,
                           "target_calls": flagged and targeted})
        pooled = {key: sum(c[key] for c in tables.values()) for key in next(iter(tables.values()))}
        summary[reference] = {"overall": pooled,
                              "exact_target_interval": wilson(pooled["target_calls"], len(records)),
                              "any_call_interval": wilson(pooled["calls"], len(records)),
                              "by_target": {k: dict(v) for k, v in tables.items()}}
    return summary


def run(cohort: int) -> None:
    start = perf_counter()
    name, q, restricted = COHORTS[cohort]
    _, layouts = match_edges(load())
    groups = [physical_strata(layout) for layout in layouts]
    eligible = [i for i, panel in enumerate(layouts) if min(map(len, panel.edges)) >= 20]
    assert len(eligible) == 6
    targets = starts(eligible, cohort, CASES, stream=30)
    total_width = sum(len(panel.body) for panel in layouts)
    CACHE.mkdir(parents=True, exist_ok=True)
    pack_path = CACHE / f"power_{name}_packets.npy"
    score_path = CACHE / f"power_{name}_scores.npy"
    packets = np.lib.format.open_memmap(
        pack_path, "w+", dtype=np.uint8,
        shape=(CASES, len(NULLS), REFERENCES + 1, total_width))
    measures = np.lib.format.open_memmap(
        score_path, "w+", dtype=float, shape=(CASES, len(NULLS), REFERENCES + 1, 2, len(NAMES), 2))
    case_records = []
    proposals = Counter()
    longest_draw = Counter()
    cap = None
    for case, target in enumerate(targets):
        if perf_counter() - start > 900:
            cap = "cohort wall cap"
            break
        chart = seeded(31, cohort, case).permutation(ALPHABET).astype(np.uint8)
        cycles = (chart[:41], chart[41:])
        observed = []
        starting_sites = []
        for p, layout in enumerate(layouts):
            word, sites = draw_plant(layout, cycles, seeded(32, cohort, case, p),
                                     q if p == target else 0., restricted and p == target)
            observed.append(word)
            starting_sites.append(sites)
        record = {"case": case, "target": name_of(target),
                  "chart": chart.tolist(), "sites": starting_sites}
        try:
            for null, label in enumerate(NULLS):
                batches = []
                for p, (layout, body) in enumerate(zip(layouts, observed)):
                    if label == "row_orientation":
                        batch, tried, max_tries = shuffle_strata(
                            body, groups[p], seeded(33, cohort, case, p))
                    else:
                        row_cycles = [int(site >= 41) for site in starting_sites[p]]
                        batch, tried, max_tries = supplied_law(
                            layout, body, cycles, row_cycles, seeded(34, cohort, case, p))
                    proposals[label] += tried
                    longest_draw[label] = max(longest_draw[label], max_tries)
                    batches.append(batch)
                packets[case, null] = np.concatenate(batches, axis=1)
                values, exposures = score(batches, layouts)
                measures[case, null] = values
                record[label] = compare(values, exposures)
        except RuntimeError as error:
            cap = str(error)
            break
        assert record[NULLS[0]]["winner"] == record[NULLS[1]]["winner"]
        assert record[NULLS[0]]["observed"] == record[NULLS[1]]["observed"]
        case_records.append(record)
    packets.flush()
    measures.flush()
    receipt = {"cohort": name, "q": q, "alternative_source": restricted, "case_records": case_records,
               "cap": cap, "completed": len(case_records),
               "summary": summarize(case_records) if case_records else None,
               "proposals": dict(proposals), "longest_draw": dict(longest_draw),
               "bulk": {path.name: {"bytes": path.stat().st_size, "sha256": digest(path)}
                        for path in (pack_path, score_path)},
               "seconds": perf_counter() - start}
    write_json(RESULTS / f"power_{name}.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("cohort", "completed", "summary", "cap",
                                                   "proposals", "seconds")}, sort_keys=True),
          flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("cohorts", nargs="+", type=int, choices=range(len(COHORTS)))
    args = parser.parse_args()
    for cohort in args.cohorts:
        run(cohort)
