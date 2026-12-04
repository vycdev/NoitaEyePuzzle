"""Match successor coordinates to isolate the two framings' predecessor effects."""
from __future__ import annotations

from collections import Counter
from dataclasses import replace
import json
from time import perf_counter

import numpy as np

from peer_gap import compare, physical_strata, shuffle_strata
from screen import (
    ARMS, CACHE, CASES, Layout, NAMES, REFERENCES, RESULTS, TOLERANCE, digest,
    exposure, format_scores, load, name_of, plant, score, seeded, starts, write_json,
)


def match_edges(layouts: list[Layout]) -> tuple[list[Layout], list[Layout]]:
    cut = []
    matched = []
    for panel in layouts:
        rows = np.empty(len(panel.body), dtype=int)
        for i, row in enumerate(panel.rows):
            rows[row] = i
        canonical, local = panel.edges
        within = canonical[rows[canonical[:, 0]] == rows[canonical[:, 1]]]
        cut.append(replace(panel, edges=(within, local)))
        targets, i, j = np.intersect1d(within[:, 1], local[:, 1], return_indices=True)
        assert np.array_equal(within[i, 1], targets)
        assert np.array_equal(local[j, 1], targets)
        matched.append(replace(panel, edges=(within[i], local[j])))
    return cut, matched


def batches_for(layouts: list[Layout], strata: list[list[np.ndarray]], bodies: list[np.ndarray],
                arm: int, case: int) -> tuple[list[np.ndarray], int, int]:
    batches = []
    total = 0
    longest = 0
    for p, (body, groups) in enumerate(zip(bodies, strata, strict=True)):
        assert len(body) == len(layouts[p].body)
        batch, attempts, worst = shuffle_strata(body, groups, seeded(21, arm, case, p))
        total += attempts
        longest = max(longest, worst)
        batches.append(batch)
    return batches, total, longest


def run() -> None:
    start = perf_counter()
    baseline = load()
    cut, matched = match_edges(baseline)
    strata = [physical_strata(layout) for layout in matched]
    eligible = [i for i, panel in enumerate(matched) if min(map(len, panel.edges)) >= 20]
    assert eligible
    CACHE.mkdir(parents=True, exist_ok=True)
    pack_path = CACHE / "matched_packets.npy"
    score_path = CACHE / "matched_scores.npy"
    packets = np.lib.format.open_memmap(
        pack_path, "w+", dtype=np.uint8, shape=(
            len(ARMS), CASES, REFERENCES + 1, sum(len(panel.body) for panel in matched)))
    scores = np.lib.format.open_memmap(
        score_path, "w+", dtype=float, shape=(len(ARMS), CASES, REFERENCES + 1, 2, len(NAMES), 2))
    case_records = []
    totals = {}
    proposals = 0
    longest_draw = 0
    for arm, name in enumerate(ARMS):
        targets = starts(eligible, arm, CASES, stream=20)
        counts = Counter({"calls": 0, "target_calls": 0, "same_worst": 0, "target_worst": 0})
        for i, target in enumerate(targets):
            case = 2000 + i
            bodies, settings = plant(matched, arm, case, target)
            batches, attempts, longest = batches_for(matched, strata, bodies, arm, case)
            proposals += attempts
            longest_draw = max(longest_draw, longest)
            packets[arm, i] = np.concatenate(batches, axis=1)
            measures, exposures = score(batches, matched)
            scores[arm, i] = measures
            assert np.array_equal(measures[:, 0, :, 1], measures[:, 1, :, 1], equal_nan=True)
            verdicts = compare(measures, exposures)
            record = {"arm": name, "case": case, "target": name_of(target),
                      "settings": settings, "comparison": verdicts}
            case_records.append(record)
            found_target = verdicts["winner"] == record["target"]
            flagged = verdicts["hits"]["gap"] is not None and verdicts["hits"]["gap"] <= 9
            counts["calls"] += flagged
            counts["target_calls"] += flagged and found_target
            counts["same_worst"] += verdicts["winner"] is not None
            counts["target_worst"] += found_target
        totals[name] = dict(counts)
    enough = (totals["wrong_step"]["target_calls"] >= 18
              and totals["common"]["calls"] <= 2 and totals["alternative_source"]["calls"] <= 2)
    packets.flush()
    scores.flush()
    rows = {}
    eye = [panel.labels[None, :] for panel in baseline]
    for name, layouts in (("primary", baseline), ("row_cut", cut), ("common_successors", matched)):
        values, counts = score(eye, layouts)
        if name == "common_successors":
            assert np.array_equal(values[:, 0, :, 1], values[:, 1, :, 1], equal_nan=True)
            point = compare(values, counts)
            eye_comp = {key: point[key] for key in ("winner", "observed")}
        rows[name] = format_scores(values[0], counts)
    eye_null = None
    if enough and eye_comp["winner"] is not None:
        eye_bodies = [panel.labels for panel in matched]
        batches, attempts, longest = batches_for(matched, strata, eye_bodies, len(ARMS), 0)
        eye_scores, eye_counts = score(batches, matched)
        eye_null = compare(eye_scores, eye_counts)
        eye_path = CACHE / "matched_eye.npy"
        np.save(eye_path, np.concatenate(batches, axis=1))
        eye_null.update({"bytes": eye_path.stat().st_size, "sha256": digest(eye_path),
                         "proposals": attempts, "longest_draw": longest})
        eye_gap = eye_null["observed"]["gap"]
        neg_tails = {}
        for arm in ARMS[1:]:
            hits = sum(record["comparison"]["observed"]["gap"] is not None
                       and record["comparison"]["observed"]["gap"] <= eye_gap + TOLERANCE
                       for record in case_records if record["arm"] == arm)
            neg_tails[arm] = (1 + hits) / (CASES + 1)
        eye_null["negative_arm_tails"] = neg_tails
        eye_null["signal"] = eye_null["hits"]["gap"] <= 4 and all(
            rank == .04 for rank in neg_tails.values())
    receipt = {"calibration": totals, "qualified": enough, "cases": case_records,
               "eligible": [name_of(p) for p in eligible],
               "framing_comparison": rows, "eye": eye_comp, "eye_null": eye_null,
               "cut_exposure": exposure(cut), "matched_exposure": exposure(matched),
               "proposals": proposals, "longest_draw": longest_draw,
               "bulk": {path.name: {"bytes": path.stat().st_size, "sha256": digest(path)}
                        for path in (pack_path, score_path)},
               "seconds": perf_counter() - start}
    write_json(RESULTS / "matched.json", receipt)
    print(json.dumps({key: receipt[key] for key in ("calibration", "qualified", "eligible",
                                                   "eye", "eye_null", "seconds")}, sort_keys=True))
    for label, frame_scores in rows.items():
        print(label, {f: min(items, key=lambda p: items[p]["residual"])
                      for f, items in frame_scores.items()})


if __name__ == "__main__":
    run()
