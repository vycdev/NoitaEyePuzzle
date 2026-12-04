"""Reconstruct W269 physical masks and audit the registered screen independently."""
from __future__ import annotations

from collections import Counter
import csv
from dataclasses import dataclass
import hashlib
from itertools import permutations
import json
from math import fsum, log
from pathlib import Path
from time import perf_counter

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W269"
CACHE = ROOT / "generated/work_W269"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
PANELS = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FRAMES = ("canonical", "row_local")
TOLERANCE = 1e-12


@dataclass(frozen=True)
class Physical:
    values: tuple[int, ...]
    mask: frozenset[int]
    native_rows: tuple[tuple[int, ...], ...]
    tracks: tuple[tuple[int, ...], ...]
    edges: tuple[list[tuple[int, int]], list[tuple[int, int]]]
    openings: tuple[list[tuple[int, int]], list[tuple[int, int]]]


def independent_layout() -> tuple[list[Physical], list[int]]:
    messages = json.loads((ROOT / "data/derived/messages.json").read_text())["messages"]
    atlas_rows = json.loads(ATLAS.read_text())["rows"]
    assert {row["id"] for row in atlas_rows} == {f"P{i:02}" for i in range(1, 19)}
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        csv_rows = list(csv.DictReader(handle))
    csv_index = {(r["message"], int(r["index"])): r for r in csv_rows}
    assert len(csv_index) == len(csv_rows) == 1036
    layouts = []
    for panel in PANELS:
        name = {"E": "east", "W": "west"}[panel[0]] + panel[1:]
        data = messages[name]
        rows = data["rows"]
        used = set()
        trigrams = []
        row_local = []
        native = []
        strata = []
        for upper in range(0, len(rows), 2):
            lower = upper + 1
            prev = len(trigrams)
            tracks = [[], []]
            for col in range(max(len(rows[upper]), len(rows[lower]))):
                which = col % 3
                if which == 0:
                    locations = ((upper, col), (upper, col + 1), (lower, col))
                elif which == 2:
                    locations = ((lower, col), (lower, col - 1), (upper, col))
                else:
                    continue
                present = [(r, c) for r, c in locations if c < len(rows[r])]
                if not present:
                    continue
                assert len(present) == 3 and not (set(locations) & used)
                used.update(locations)
                digits = "".join(str(rows[r][c]) for r, c in locations)
                value = int(digits, 5)
                raw = len(trigrams)
                orientation = ("up", "down")[which // 2]
                saved = data["trigrams"][raw]
                external = csv_index.pop((name, raw))
                assert (saved["coordinates"], saved["value"], saved["type"]) == (
                    [list(pair) for pair in locations], value, orientation)
                assert (int(external["row_pair"]), external["digits_base5"],
                        external["type"], int(external["value"])) == (
                            upper // 2, digits, orientation, value)
                trigrams.append(value)
                if raw:
                    tracks[which // 2].append(raw - 1)
            row_local.append(tuple(tracks[0] + list(reversed(tracks[1]))))
            strata.extend(map(tuple, tracks))
            native.append(tuple(raw - 1 for raw in range(max(1, prev), len(trigrams))))
        assert used == {(r, c) for r, row in enumerate(rows) for c in range(len(row))}
        assert trigrams == data["values"]
        body = tuple(trigrams[1:])
        assert body[0] == 66 and len(body) == sum(map(len, row_local))
        atlas_mask = frozenset(
            i for row in atlas_rows for p, (a, b) in zip(row["bodies"], row["coordinates"])
            if panel == p for i in range(a, b))
        assert not atlas_mask.intersection(range(24))
        mask = frozenset(range(24)) | atlas_mask
        paths = ((tuple(range(len(body))),), row_local)
        edges = tuple([(a, b) for line in path for a, b in zip(line, line[1:])
                       if a not in mask and b not in mask] for path in paths)
        openings = tuple([(a, b) for line in path for a, b in zip(line, line[1:])
                          if a < 24 and b < 24] for path in paths)
        layouts.append(Physical(body, mask, tuple(native), tuple(strata), edges, openings))
    assert not csv_index
    values = {name: panel.values for name, panel in zip(PANELS, layouts)}
    for row in atlas_rows:
        left, right = [
            values[panel][a:b] for panel, (a, b) in zip(row["bodies"], row["coordinates"])]
        assert len(left) == len(right) == row["length"]
        assert all((left[a] == left[b]) == (right[a] == right[b])
                   for a in range(len(left)) for b in range(a))
    labels = sorted({v for panel in layouts for v in panel.values})
    assert len(labels) == 83
    return layouts, labels


def direct_scores(bodies: list[list[int]], edges: list[list[tuple[int, int]]]
                  ) -> list[tuple[float, float]]:
    pairs = [Counter((line[a], line[b]) for a, b in order)
             for line, order in zip(bodies, edges)]
    prior = [Counter() for _ in pairs]
    future = [Counter() for _ in pairs]
    shared_pair, shared_prior, shared_future = Counter(), Counter(), Counter()
    for own_pair, own_prior, own_future in zip(pairs, prior, future):
        for (a, b), count in own_pair.items():
            own_prior[a] += count
            own_future[b] += count
        shared_pair.update(own_pair)
        shared_prior.update(own_prior)
        shared_future.update(own_future)
    total = sum(map(len, edges))
    scores = []
    for own_pair, own_prior, own_future, length in zip(pairs, prior, future, map(len, edges)):
        transition_terms = []
        for (a, b), trial_count in own_pair.items():
            conditional = (1 + shared_pair[a, b] - trial_count) / (
                83 + shared_prior[a] - own_prior[a])
            transition_terms.append(trial_count * log(conditional))
        unigram_terms = [
            count * log((1 + shared_future[b] - count) / (83 + total - length))
            for b, count in own_future.items()
        ]
        scores.append((fsum(transition_terms) / length, fsum(unigram_terms) / length)
                      if length else (float("nan"), float("nan")))
    return scores


def direct_pick(scores: list[list[tuple[float, float]]], edge_counts: list[list[int]],
                minimum: int = 20
                ) -> tuple[list[str | None], str | None, float | None]:
    chosen = []
    values = []
    for view, counts in zip(scores, edge_counts):
        ordered = sorted((transition - unigram, p)
                         for p, ((transition, unigram), n) in enumerate(zip(view, counts)) if n)
        if ordered and (len(ordered) == 1 or ordered[1][0] > ordered[0][0] + TOLERANCE):
            values.append(ordered[0][0])
            chosen.append(ordered[0][1])
        else:
            chosen.append(None)
    winner = None
    joint = None
    if chosen[0] is not None and chosen[0] == chosen[1] and min(
            counts[chosen[0]] for counts in edge_counts) >= minimum:
        winner = PANELS[chosen[0]]
        joint = max(values)
    return [PANELS[p] if p is not None else None for p in chosen], winner, joint


def check_small() -> dict:
    # First panel has two observations with a single predecessor. The training
    # pair multiset of the remaining panels is exactly {(0,1),(0,2),(2,1)}.
    values = [[0, 1, 0, 2], [0, 1, 2], [0, 2, 1], [1]]
    edges = [[(0, 1), (2, 3)], [(0, 1)], [(0, 1), (1, 2)], []]
    answers = direct_scores(values, edges)
    assert abs(answers[0][0] - log(2 / 85)) < TOLERANCE
    assert abs(answers[0][1] - (log(3 / 86) + log(2 / 86)) / 2) < TOLERANCE
    assert np.isnan(answers[-1][0])
    counts = [[25] * 9, [25] * 9]
    tied = [(0., 0.)] * 9
    clean = [(-float(i), 0.) for i in range(9)]
    assert direct_pick([clean, clean], counts) == (["E5", "E5"], "E5", -8.)
    assert direct_pick([tied, clean], counts) == ([None, "E5"], None, None)
    assert direct_pick([clean[::-1], clean], counts) == (["E1", "E5"], None, None)
    counts[1][-1] = 19
    assert direct_pick([clean, clean], counts) == (["E5", "E5"], None, None)
    # Condition on identical labels in the shuffle source, on two fixed
    # cells, and on no doubles. Every index-permutation has equal mass.
    legal = Counter()
    multiset = [0, 0, 1, 2]
    for order in permutations(range(len(multiset))):
        x, y, z, w = [multiset[i] for i in order]
        candidate = (2, x, y, 1, z, w)
        if all(a != b for a, b in zip(candidate, candidate[1:])):
            legal[candidate] += 1
    assert len(legal) == 3 and set(legal.values()) == {2}
    return {"tiny_equal_mass_words": len(legal), "selector_cases": 4}


def match_generator(record: dict, layouts: list[Physical], bodies: list[list[int]], arm: str
                    ) -> None:
    chart = record["settings"]["chart"]
    assert sorted(chart) == list(range(83))
    for panel, physical, series, origins in zip(
            PANELS, layouts, bodies, record["settings"]["row_starts"]):
        step = 5 if arm == "wrong_step" and panel == record["target"] else 1
        for indices, origin in zip(physical.native_rows, origins, strict=True):
            block = chart[:41] if origin < 41 else chart[41:]
            assert 0 <= origin < 83 and (
                arm != "alternative_source" or panel != record["target"] or origin < 41)
            assert all(series[i] == block[(origin - 41 * (origin >= 41) + step * k)
                                          % len(block)] for k, i in enumerate(indices))


def verify() -> None:
    start = perf_counter()
    fixtures = check_small()
    layout, labels = independent_layout()
    primary = json.loads((RESULTS / "primary.json").read_text())
    for name, shape in zip(PANELS, layout):
        data = primary["exposure"][name]
        assert len(shape.values) == data["length"] and sorted(shape.mask) == data["mask"]
        for frame, edges, openings in zip(FRAMES, shape.edges, shape.openings):
            assert [list(pair) for pair in edges] == data["pairs"][frame]
            assert [list(pair) for pair in openings] == data["opening_pairs"][frame]
    for name, entry in primary["bulk"].items():
        path = CACHE / name
        assert path.stat().st_size == entry["bytes"]
        assert hashlib.sha256(path.read_bytes()).hexdigest() == entry["sha256"]
    packets = np.load(CACHE / "primary_packets.npy", mmap_mode="r")
    expected = np.load(CACHE / "primary_scores.npy", mmap_mode="r")
    cuts = np.cumsum([len(x.values) for x in layout])[:-1]
    directed = [[item.edges[f] for item in layout] for f in range(2)]
    edge_counts = [[len(e) for e in frame] for frame in directed]
    held_out = []
    max_error = 0.
    replayed_counts = Counter()
    calibration = primary["calibration_packets"]
    condition_indices = [sorted(panel.mask) for panel in layout]
    ragged = [np.arange(len(panel.values)) for panel in layout]
    for case, batch in enumerate(packets):
        blocks = np.split(batch, cuts, axis=1)
        for mask, part, indices in zip(condition_indices, blocks, ragged):
            assert np.all(part[:, mask] == part[0, mask])
            assert np.all(np.diff(part.astype(int), axis=1) != 0)
            assert np.all(np.sort(part, axis=1) == np.sort(part[:1], axis=1))
            assert part.shape[1] == len(indices)
        hits = 0
        reference_counts = Counter()
        for i, vector in enumerate(batch):
            words = [chunk.tolist() for chunk in np.split(vector, cuts)]
            scores = [direct_scores(words, frame) for frame in directed]
            max_error = max(max_error, float(np.nanmax(np.abs(np.array(scores) - expected[case, i]))))
            assert max_error < TOLERANCE
            worst, candidate, joint = direct_pick(scores, edge_counts)
            if i == 0:
                if case == 0:
                    record = primary["eye"]
                    ranks = {value: ix for ix, value in enumerate(labels)}
                    assert words == [[ranks[v] for v in panel.values] for panel in layout]
                else:
                    arm = ("wrong_step", "common", "alternative_source")[(case - 1) // 24]
                    record = calibration[arm][(case - 1) % 24]
                    match_generator(record, layout, words, arm)
                assert worst == [record["worst_by_framing"][f] for f in FRAMES]
                assert candidate == record["candidate"]
                assert (joint is None) == (record["joint"] is None)
                if joint is not None:
                    assert abs(joint - record["joint"]) < TOLERANCE
                threshold = joint
                continue
            if candidate is not None:
                reference_counts[candidate] += 1
            if threshold is not None and joint is not None and joint <= threshold + TOLERANCE:
                hits += 1
            if case == 0:
                replayed = record["references"][i - 1]
                assert [candidate, *worst] == [replayed[0], *replayed[2:]]
                assert (joint is None) == (replayed[1] is None)
                if joint is not None:
                    assert abs(joint - replayed[1]) < TOLERANCE
        assert all(reference_counts[name] == record["reference_candidates"][name]
                   for name in PANELS)
        assert record["inclusive_hits"] == (hits if threshold is not None else None)
        assert record["p"] == ((1 + hits) / len(batch) if threshold is not None else None)
        if case and record["p"] is not None and record["p"] <= .05:
            replayed_counts[arm, "calls"] += 1
            if arm == "wrong_step":
                column = "correct" if record["candidate"] == record["target"] else "wrong"
                replayed_counts[arm, column] += 1
        held_out.append(threshold)
    for arm, totals in primary["calibration"].items():
        assert all(replayed_counts[arm, kind] == count for kind, count in totals.items())
    if held_out[0] is not None:
        for i, arm in enumerate(("common", "alternative_source"), start=1):
            count = sum(x is not None and x <= held_out[0] + TOLERANCE
                        for x in held_out[1 + 24 * i:1 + 24 * (i + 1)])
            assert primary["negative_arm_tails"][arm] == (1 + count) / 25
    else:
        assert all(tail is None for tail in primary["negative_arm_tails"].values())
    for f, frame in enumerate(FRAMES):
        eye = [b[0].tolist() for b in np.split(packets[0], cuts, axis=1)]
        openings = [item.openings[f] for item in layout]
        for name, n, prediction in zip(PANELS, map(len, openings), direct_scores(eye, openings)):
            recorded = primary["eye"]["opening_only"][frame][name]
            assert recorded["count"] == n
            for key, actual in zip(("transition", "unigram"), prediction):
                assert abs(actual - recorded[key]) < TOLERANCE
    receipt = {"max_score_delta": max_error, "framed_trigrams": sum(len(x.values) + 1 for x in layout),
               "physical_eyes": 3 * sum(len(x.values) + 1 for x in layout),
               "atlas_legs": 36, "paired_null_packets": len(packets) * (packets.shape[1] - 1),
               "calibration_packets": len(packets) - 1,
               "panel_framing_scores": len(packets) * packets.shape[1] * 18 + 18,
               "small_controls": fixtures, "seconds": perf_counter() - start}
    (RESULTS / "replay.json").write_text(json.dumps(receipt, sort_keys=True) + "\n")
    print(json.dumps(receipt, sort_keys=True))


if __name__ == "__main__":
    verify()
