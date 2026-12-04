"""W269's paired, leave-one-panel-out transition screen."""
from __future__ import annotations

import argparse
from collections import defaultdict
import csv
from dataclasses import dataclass
import hashlib
import json
from pathlib import Path
import re
from time import perf_counter

import numpy as np


ROOT = Path(__file__).resolve().parents[3]
ATLAS_NOTE = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
TRIGRAMS = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W269"
CACHE = ROOT / "generated/work_W269"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
LONG_NAMES = dict(zip(NAMES, ("east1", "west1", "east2", "west2", "east3",
                             "west3", "east4", "west4", "east5")))
ALPHABET = 83
SEED = 20261203269
REFERENCES = 199
CASES = 24
PROPOSALS = 4096
TOLERANCE = 1e-12
FRAMINGS = ("canonical", "row_local")
ARMS = ("wrong_step", "common", "alternative_source")


@dataclass(frozen=True)
class Layout:
    body: np.ndarray
    labels: np.ndarray
    masked: np.ndarray
    rows: tuple[np.ndarray, ...]
    edges: tuple[np.ndarray, ...]
    opening: tuple[np.ndarray, ...]


def seeded(*key: int) -> np.random.Generator:
    return np.random.default_rng(np.random.SeedSequence([SEED, *key]))


def eligible(paths: tuple[np.ndarray, ...], keep: np.ndarray) -> np.ndarray:
    steps = np.concatenate([
        np.column_stack((order[:-1], order[1:])) for order in paths])
    return steps[np.all(keep[steps], axis=1)]


def load() -> list[Layout]:
    """Build the primary framing from CSV and the atlas's printed table."""
    passages = defaultdict(list)
    table_row = re.compile(
        r"^\| P(\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)")
    found = []
    for line in ATLAS_NOTE.read_text().splitlines():
        match = table_row.match(line)
        if match:
            name, left, right, other, start, end = match.groups()[1:]
            passages[name].append((int(left), int(right)))
            passages[other].append((int(start), int(end)))
            found.append(int(match[1]))
    assert found == list(range(1, 19))

    panels = {key: [] for key in LONG_NAMES.values()}
    with TRIGRAMS.open(newline="") as handle:
        for record in csv.DictReader(handle):
            panels[record["message"]].append(record)
    inventory = sorted({
        int(record["value"]) for records in panels.values() for record in records[1:]})
    assert len(inventory) == ALPHABET
    ranks = {label: rank for rank, label in enumerate(inventory)}
    layouts = []
    for name in NAMES:
        records = panels[LONG_NAMES[name]]
        assert [int(r["index"]) for r in records] == list(range(len(records)))
        body = np.array([int(r["value"]) for r in records[1:]], dtype=np.uint8)
        assert body[0] == 66 and np.all(body[1:] != body[:-1])
        labels = np.array([ranks[label] for label in body], dtype=np.uint8)
        canonical = np.arange(len(body))
        native_rows = defaultdict(list)
        orient = defaultdict(lambda: {"up": [], "down": []})
        for i, record in enumerate(records[1:]):
            row = int(record["row_pair"])
            native_rows[row].append(i)
            orient[row][record["type"]].append(i)
        rows = tuple(np.array(positions) for positions in native_rows.values())
        row_local = tuple(np.array(types["up"] + types["down"][::-1])
                          for types in orient.values())
        assert sorted(np.concatenate(row_local)) == list(canonical)
        opening = canonical < 24
        masked = opening.copy()
        for start, stop in passages[name]:
            assert 0 <= start < stop <= len(body)
            masked[start:stop] = True
        paths = ((canonical,), row_local)
        layouts.append(Layout(body, labels, masked, rows,
                              tuple(eligible(path, ~masked) for path in paths),
                              tuple(eligible(path, opening) for path in paths)))
    return layouts


def exposure(layouts: list[Layout]) -> dict:
    return {
        name: {
            "length": len(panel.body),
            "mask": np.flatnonzero(panel.masked).tolist(),
            "canonical_row_sizes": [len(row) for row in panel.rows],
            "pairs": {frame: edges.tolist()
                      for frame, edges in zip(FRAMINGS, panel.edges)},
            "opening_pairs": {frame: edges.tolist()
                              for frame, edges in zip(FRAMINGS, panel.opening)},
        }
        for name, panel in zip(NAMES, layouts)
    }


def score(packets: list[np.ndarray], layout: list[Layout], opening: bool = False
          ) -> tuple[np.ndarray, np.ndarray]:
    """Average training transition and unigram log-likelihoods for both views."""
    count = len(packets[0])
    scores = np.full((count, 2, len(layout), 2), np.nan)
    exposures = np.zeros((2, len(layout)), dtype=int)
    indices = np.arange(count)[:, None]
    for f in range(2):
        pairs = [(panel.opening if opening else panel.edges)[f] for panel in layout]
        exposures[f] = [len(edges) for edges in pairs]
        joint = np.zeros((count, ALPHABET, ALPHABET), dtype=np.int16)
        observations = []
        for batch, edges in zip(packets, pairs):
            first, second = (batch[:, edges[:, i]] for i in (0, 1))
            np.add.at(joint, (indices, first, second), 1)
            observations.append((first, second))
        out = joint.sum(axis=2)
        into = joint.sum(axis=1)
        for panel, ((first, second), n) in enumerate(zip(observations, exposures[f])):
            if not n:
                continue
            own = np.zeros_like(joint)
            np.add.at(own, (indices, first, second), 1)
            train_first = out - own.sum(axis=2)
            train_second = into - own.sum(axis=1)
            train = joint[indices, first, second] - own[indices, first, second]
            predictor = (np.log1p(train.astype(float))
                         - np.log(ALPHABET + train_first[indices, first]))
            baseline = (np.log1p(train_second[indices, second])
                        - np.log(ALPHABET + exposures[f].sum() - n))
            scores[:, f, panel, 0] = predictor.mean(axis=1)
            scores[:, f, panel, 1] = baseline.mean(axis=1)
    return scores, exposures


def select(scores: np.ndarray, exposures: np.ndarray, minimum: int = 20
           ) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    differences = scores[..., 0] - scores[..., 1]
    numeric = np.where(np.isnan(differences), np.inf, differences)
    least = numeric.min(axis=-1, keepdims=True)
    tied = numeric <= least + TOLERANCE
    worst = np.where((tied.sum(axis=-1) == 1) & np.isfinite(least[..., 0]),
                     numeric.argmin(axis=-1), -1)
    first, second = worst.T
    valid = (first >= 0) & (first == second) & (exposures.min(axis=0)[first] >= minimum)
    same = np.where(valid, first, -1)
    joint = np.where(valid, numeric[np.arange(len(scores)), :, first].max(axis=1), np.inf)
    return worst, same, joint


def starts(eligible_panels: list[int], arm: int, n: int, stream: int = 1) -> list[int]:
    """Shuffle each full cycle of designated-panel placements independently."""
    rng = seeded(stream, arm)
    chosen = []
    while len(chosen) < n:
        chosen.extend(rng.permutation(eligible_panels).tolist())
    return chosen[:n]


def plant(layouts: list[Layout], arm: int, case: int, target: int
          ) -> tuple[list[np.ndarray], dict]:
    chart = seeded(2, arm, case).permutation(ALPHABET).astype(np.uint8)
    cycles = (chart[:41], chart[41:])
    panels = []
    row_starts = []
    for index, layout in enumerate(layouts):
        rng = seeded(3, arm, case, index)
        body = np.empty_like(layout.labels)
        step = 5 if arm == 0 and index == target else 1
        sites = 41 if arm == 2 and index == target else ALPHABET
        panel_starts = []
        for row in layout.rows:
            for _ in range(PROPOSALS):
                site = int(rng.integers(sites))
                if row[0] == 0 or chart[site] != body[row[0] - 1]:
                    break
            else:
                raise RuntimeError("plant row-start cap")
            panel_starts.append(site)
            cycle, position = (cycles[0], site) if site < 41 else (cycles[1], site - 41)
            body[row] = cycle[(position + step * np.arange(len(row))) % len(cycle)]
        panels.append(body)
        row_starts.append(panel_starts)
    return panels, {"chart": chart.tolist(), "row_starts": row_starts}


def shuffle_panel(body: np.ndarray, writable: np.ndarray, rng: np.random.Generator,
                  n: int = REFERENCES) -> tuple[np.ndarray, int, int]:
    """Uniform fixed-stratum permutations conditional on no canonical doubles."""
    batch = np.repeat(body[None, :], n + 1, axis=0)
    values = body[writable]
    attempts = 0
    worst = 0
    for candidate in batch[1:]:
        for attempt in range(1, PROPOSALS + 1):
            candidate[writable] = rng.permutation(values)
            if np.all(candidate[1:] != candidate[:-1]):
                break
        else:
            raise RuntimeError("fixed-mask permutation cap")
        attempts += attempt
        worst = max(worst, attempt)
    return batch, attempts, worst


def packet_stats(batches: list[np.ndarray], layouts: list[Layout], include_refs: bool
                 ) -> tuple[np.ndarray, dict]:
    scores, exposures = score(batches, layouts)
    worst, candidates, joint = select(scores, exposures)
    hits = int(np.sum(joint[1:] <= joint[0] + TOLERANCE)) if candidates[0] >= 0 else None
    comparisons = [name_of(panel) for panel in worst[0]]
    receipt = {
        "worst_by_framing": dict(zip(FRAMINGS, comparisons)),
        "candidate": name_of(candidates[0]),
        "joint": finite(joint[0]),
        "inclusive_hits": hits,
        "p": (1 + hits) / len(joint) if hits is not None else None,
        "reference_candidates": {name: int(np.sum(candidates[1:] == index))
                                 for index, name in enumerate(NAMES)},
        "scores": format_scores(scores[0], exposures),
    }
    if include_refs:
        receipt["references"] = [
            [name_of(candidate), finite(stat), *[name_of(panel) for panel in two_worst]]
            for candidate, stat, two_worst in zip(candidates[1:], joint[1:], worst[1:])]
    return scores, receipt


def name_of(index: int) -> str | None:
    return NAMES[index] if index >= 0 else None


def finite(number: float) -> float | None:
    return float(number) if np.isfinite(number) else None


def format_scores(scores: np.ndarray, exposures: np.ndarray) -> dict:
    return {
        frame: {
            name: {
                "count": int(exposures[f, p]),
                "transition": finite(scores[f, p, 0]),
                "unigram": finite(scores[f, p, 1]),
                "residual": finite(scores[f, p, 0] - scores[f, p, 1]),
            }
            for p, name in enumerate(NAMES)
        }
        for f, frame in enumerate(FRAMINGS)
    }


def write_json(path: Path, receipt: dict) -> None:
    path.write_text(json.dumps(receipt, sort_keys=True, separators=(",", ":"), allow_nan=False)
                    + "\n")


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def run(layouts: list[Layout]) -> None:
    start = perf_counter()
    qualified = [i for i, panel in enumerate(layouts) if min(map(len, panel.edges)) >= 20]
    assert qualified
    lengths = [len(panel.body) for panel in layouts]
    CACHE.mkdir(parents=True, exist_ok=True)
    trace_path = CACHE / "primary_packets.npy"
    score_path = CACHE / "primary_scores.npy"
    cases = 1 + len(ARMS) * CASES
    trace = np.lib.format.open_memmap(
        trace_path, "w+", dtype=np.uint8, shape=(cases, REFERENCES + 1, sum(lengths)))
    score_trace = np.lib.format.open_memmap(
        score_path, "w+", dtype=float, shape=(cases, REFERENCES + 1, 2, len(NAMES), 2))
    receipts = {name: [] for name in ARMS}
    attempts = 0
    maximum = 0
    for arm in range(len(ARMS) + 1):
        eye = arm == len(ARMS)
        targets = [-1] if eye else starts(qualified, arm, CASES)
        for i, target in enumerate(targets):
            if eye:
                bodies, settings = [panel.labels for panel in layouts], None
                trace_index = 0
            else:
                bodies, settings = plant(layouts, arm, i, target)
                trace_index = 1 + arm * CASES + i
            batches = []
            for p, (body, panel) in enumerate(zip(bodies, layouts)):
                batch, used, worst = shuffle_panel(body, ~panel.masked, seeded(4, arm, i, p))
                attempts += used
                maximum = max(maximum, worst)
                batches.append(batch)
            trace[trace_index] = np.concatenate(batches, axis=1)
            score_trace[trace_index], stats = packet_stats(batches, layouts, include_refs=eye)
            if not eye:
                stats.update({"case": i, "target": name_of(target), "settings": settings})
                receipts[ARMS[arm]].append(stats)
                continue
            eye_stats = stats
            openings, exposures = score([batch[:1] for batch in batches], layouts, opening=True)
            eye_stats["opening_only"] = format_scores(openings[0], exposures)
    trace.flush()
    score_trace.flush()
    totals = {}
    for arm, records in receipts.items():
        calls = [r for r in records if r["p"] is not None and r["p"] <= .05]
        totals[arm] = {"calls": len(calls)}
        if arm == "wrong_step":
            correct = sum(row["candidate"] == row["target"] for row in calls)
            totals[arm].update(correct=correct, wrong=len(calls) - correct)
    enough = (totals["wrong_step"]["correct"] >= 18
              and totals["common"]["calls"] <= 2
              and totals["alternative_source"]["calls"] <= 2)
    extra_tails = {
        arm: (1 + sum(r["joint"] is not None
                     and r["joint"] <= eye_stats["joint"] + TOLERANCE
                     for r in receipts[arm])) / (CASES + 1)
        if eye_stats["joint"] is not None else None
        for arm in ARMS[1:]
    }
    signal = (enough and eye_stats["p"] is not None and eye_stats["p"] <= .05
              and all(value == .04 for value in extra_tails.values()))
    receipt = {
        "seed": SEED, "names": NAMES, "exposure": exposure(layouts),
        "eligible": [name_of(p) for p in qualified], "calibration": totals,
        "calibration_qualified": enough, "eye": eye_stats, "calibration_packets": receipts,
        "negative_arm_tails": extra_tails, "signal": signal,
        "proposals": attempts, "longest_draw": maximum,
        "bulk": {path.name: {"bytes": path.stat().st_size, "sha256": digest(path)}
                 for path in (trace_path, score_path)},
        "seconds": perf_counter() - start,
    }
    write_json(RESULTS / "primary.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("eligible", "calibration", "calibration_qualified", "negative_arm_tails",
                       "signal", "proposals", "longest_draw", "seconds")}, sort_keys=True))
    print({key: eye_stats[key] for key in ("worst_by_framing", "candidate", "joint", "p")})


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("exposure", "primary"))
    args = parser.parse_args()
    layouts = load()
    if args.stage == "exposure":
        print(json.dumps({key: {"length": item["length"], "masked": len(item["mask"]),
                                "edges": {f: len(pairs) for f, pairs in item["pairs"].items()}}
                          for key, item in exposure(layouts).items()}))
    else:
        run(layouts)
