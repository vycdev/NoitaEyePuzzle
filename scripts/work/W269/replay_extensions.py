"""Audit conditional tests by coordinate reconstruction and independent tallying."""
from __future__ import annotations

import argparse
from collections import Counter
import hashlib
import json
from statistics import median
from time import perf_counter

import numpy as np

from replay import (
    CACHE, FRAMES, PANELS, RESULTS, TOLERANCE, direct_pick, direct_scores,
    independent_layout, match_generator,
)


ARMS = ("wrong_step", "common", "alternative_source")


def split_widths(physical: list) -> np.ndarray:
    return np.cumsum([len(x.values) for x in physical])[:-1]


def views(physical: list, framing: str) -> list:
    people = []
    for shape in physical:
        canonical, local = shape.edges
        if framing == "primary":
            people.append((canonical, local))
            continue
        row_number = {position: row for row, indices in enumerate(shape.native_rows)
                      for position in indices}
        inside_row = [(a, b) for a, b in canonical if row_number[a] == row_number[b]]
        if framing == "row_cut":
            people.append((inside_row, local))
            continue
        first = {b: a for a, b in inside_row}
        second = {b: a for a, b in local}
        destinations = sorted(first.keys() & second.keys())
        people.append(([(first[b], b) for b in destinations],
                       [(second[b], b) for b in destinations]))
    return list(zip(*people))


def audited_histograms(batch: np.ndarray, physical: list, condition_strata: bool) -> int:
    histograms = 0
    for part, shape in zip(np.split(batch, split_widths(physical), axis=1), physical):
        mask = sorted(shape.mask)
        assert np.all(part[:, mask] == part[0, mask])
        assert np.all(part[:, 1:] != part[:, :-1])
        groups = shape.tracks if condition_strata else (range(len(shape.values)),)
        for group in groups:
            unlocked = [i for i in group if i not in shape.mask]
            labels = part[:, unlocked]
            assert np.all(np.sort(labels, axis=1) == np.sort(labels[:1], axis=1))
            histograms += len(batch) - 1
    return histograms


def no_dupes(batch: np.ndarray, physical: list) -> None:
    for part in np.split(batch, split_widths(physical), axis=1):
        assert np.all(part[:, 1:] != part[:, :-1])


def audit_scores(batch: np.ndarray, frame: list, cuts: np.ndarray) -> np.ndarray:
    replayed = np.empty((len(batch), 2, 9, 2))
    for sample, data in zip(batch, replayed):
        words = [body.tolist() for body in np.split(sample, cuts)]
        for f, edges in enumerate(frame):
            data[f] = direct_scores(words, edges)
    return replayed


def picked_stats(array: np.ndarray, frame: list, minimum: int = 20) -> dict:
    edge_counts = [[len(e) for e in view] for view in frame]
    winner = None
    observed = {"gap": None, "raw": None}
    hits = {"gap": None, "raw": None}
    qualified = 0
    for i, measures in enumerate(array):
        _, name, raw = direct_pick(measures, edge_counts, minimum)
        if name is None:
            continue
        j = PANELS.index(name)
        residuals = np.subtract(measures[..., 0], measures[..., 1])
        gap = max(row[j] - median(
            float(value) for p, value in enumerate(row) if p != j and np.isfinite(value))
                  for row in residuals)
        if not i:
            winner = name
            observed = {"gap": gap, "raw": raw}
            hits = {"gap": 0, "raw": 0}
            continue
        qualified += 1
        if winner is not None:
            hits["gap"] += gap <= observed["gap"] + TOLERANCE
            hits["raw"] += raw <= observed["raw"] + TOLERANCE
    return {"winner": winner, "observed": observed, "hits": hits,
            "reference_candidates": qualified}


def compare_dict(actual: dict, expected: dict) -> None:
    for key in ("winner", "hits", "reference_candidates"):
        if key in expected:
            assert actual[key] == expected[key]
    for key, value in actual["observed"].items():
        truth = expected["observed"][key]
        assert (value is None) == (truth is None)
        if value is not None:
            assert abs(value - truth) < TOLERANCE


def checked_bulk(data: dict) -> dict:
    cache = {}
    for filename, pin in data["bulk"].items():
        path = CACHE / filename
        assert path.stat().st_size == pin["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == pin["sha256"]
        cache[filename] = np.load(path, mmap_mode="r")
    return cache


def verify_mode(mode: str) -> dict:
    start = perf_counter()
    physical, glyphs = independent_layout()
    data = json.loads((RESULTS / f"{mode}.json").read_text())
    cache = checked_bulk(data)
    packets = cache[f"{mode}_packets.npy"]
    measurements = cache[f"{mode}_scores.npy"]
    diagnostic = mode == "peer_gap"
    frame = views(physical, "primary" if diagnostic else "common_successors")
    cuts = split_widths(physical)
    histogram_checks = 0
    recomputed = 0
    max_error = 0.
    totals = Counter()
    if not diagnostic:
        for declaration, framing in (("matched", "common_successors"), ("cut", "row_cut")):
            independently = views(physical, framing)
            for i, name in enumerate(PANELS):
                for f, view in enumerate(FRAMES):
                    expected = data[f"{declaration}_exposure"][name]["pairs"][view]
                    assert [list(pair) for pair in independently[f][i]] == expected
            if declaration == "matched":
                for c, r in zip(*independently):
                    assert [b for _, b in c] == [b for _, b in r]
    for arm_i, arm in enumerate(ARMS):
        for j in range(packets.shape[1]):
            record = data["case_records" if diagnostic else "cases"][arm_i * 24 + j]
            assert record["arm"] == arm
            case_packets = packets[arm_i, j] if diagnostic else packets[arm_i, j][None, :]
            case_scores = measurements[arm_i, j] if diagnostic else measurements[arm_i, j][None, :]
            for k, (batch, scores) in enumerate(zip(case_packets, case_scores, strict=True)):
                observed = [b.tolist() for b in np.split(batch[0], cuts)]
                match_generator(record, physical, observed, arm)
                stratified = not diagnostic or k == 1
                histogram_checks += audited_histograms(batch, physical, stratified)
                if j < 2:
                    rebuilt = audit_scores(batch, frame, cuts)
                    max_error = max(max_error, float(np.nanmax(np.abs(rebuilt - scores))))
                    recomputed += len(batch)
                    assert max_error < TOLERANCE
                if not diagnostic:
                    assert np.array_equal(scores[:, 0, :, 1], scores[:, 1, :, 1], equal_nan=True)
                name = ("panel", "row_orientation")[k] if diagnostic else "comparison"
                result = picked_stats(scores, frame)
                compare_dict(result, record[name])
                if result["winner"] is not None:
                    totals[arm, name, "same_worst"] += 1
                    target_hit = result["winner"] == record["target"]
                    totals[arm, name, "target_worst"] += target_hit
                    for stat, hits in result["hits"].items():
                        if hits <= 9:
                            totals[arm, name, stat, "calls"] += 1
                            totals[arm, name, stat, "target_calls"] += target_hit

    if diagnostic:
        for null, kinds in data["summary"].items():
            for kind, results in kinds.items():
                for arm, numbers in results.items():
                    assert numbers["selected"] == totals[arm, null, "same_worst"]
                    assert numbers["target_selections"] == totals[arm, null, "target_worst"]
                    assert all(numbers[t] == totals[arm, null, kind, t]
                               for t in ("calls", "target_calls"))
    else:
        for arm, numbers in data["calibration"].items():
            assert all(numbers[t] == totals[arm, "comparison", t]
                       for t in ("same_worst", "target_worst"))
            assert all(numbers[t] == totals[arm, "comparison", "gap", t]
                       for t in ("calls", "target_calls"))
        ranks = {glyph: v for v, glyph in enumerate(glyphs)}
        eye = np.array([[ranks[v] for panel in physical for v in panel.values]])
        for framing, original in data["framing_comparison"].items():
            eye_frame = views(physical, framing)
            replayed = audit_scores(eye, eye_frame, cuts)
            for f, view in enumerate(FRAMES):
                for p, name in enumerate(PANELS):
                    saved = original[view][name]
                    assert saved["count"] == len(eye_frame[f][p])
                    for l, kind in enumerate(("transition", "unigram")):
                        assert abs(saved[kind] - replayed[0, f, p, l]) < TOLERANCE
            if framing == "common_successors":
                compared = picked_stats(replayed, eye_frame)
                compare_dict(compared, data["eye"])
        null = data["eye_null"]
        assert null is not None
        path = CACHE / "matched_eye.npy"
        assert path.stat().st_size == null["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == null["sha256"]
        batch = np.load(path)
        assert np.array_equal(batch[:1], eye)
        histogram_checks += audited_histograms(batch, physical, True)
        replayed = audit_scores(batch, frame, cuts)
        assert np.array_equal(replayed[:, 0, :, 1], replayed[:, 1, :, 1], equal_nan=True)
        result = picked_stats(replayed, frame)
        compare_dict(result, null)
        recomputed += len(batch)
        for arm in ARMS[1:]:
            scores = [case["comparison"]["observed"]["gap"] for case in data["cases"]
                      if case["arm"] == arm]
            hits = sum(s is not None and s <= result["observed"]["gap"] + TOLERANCE for s in scores)
            assert null["negative_arm_tails"][arm] == (1 + hits) / 25

    return {"packets_recomputed": recomputed, "packet_selectors_replayed":
            int(np.prod(packets.shape[:-1])) + (0 if diagnostic else len(batch)),
            "histograms_checked": histogram_checks, "max_score_delta": max_error,
            "seconds": perf_counter() - start}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("modes", nargs="+", choices=("peer_gap", "matched"))
    args = parser.parse_args()
    outcomes = {mode: verify_mode(mode) for mode in args.modes}
    text = json.dumps(outcomes, sort_keys=True) + "\n"
    (RESULTS / "extension_replay.json").write_text(text)
    print(text, end="")
