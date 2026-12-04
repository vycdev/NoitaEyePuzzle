"""Fresh calibration of peer gaps and native-row/orientation shuffle references."""
from __future__ import annotations

from collections import Counter
import json
from time import perf_counter

import numpy as np

from screen import (
    ARMS, CACHE, CASES, Layout, NAMES, PROPOSALS, REFERENCES, RESULTS, TOLERANCE,
    digest, load, name_of, plant, score, seeded, select, shuffle_panel, starts, write_json,
)


NULLS = ("panel", "row_orientation")
STATISTICS = ("raw", "gap")


def physical_strata(layout: Layout) -> list[np.ndarray]:
    """The first body row begins with a down triangle after dropping raw 0."""
    groups = []
    for i, row in enumerate(layout.rows):
        for parity in ((1, 0) if i == 0 else (0, 1)):
            track = row[parity::2]
            movable = track[~layout.masked[track]]
            if len(movable):
                groups.append(movable)
    assert sorted(np.concatenate(groups)) == np.flatnonzero(~layout.masked).tolist()
    return groups


def shuffle_strata(body: np.ndarray, groups: list[np.ndarray], rng: np.random.Generator,
                   n: int = REFERENCES) -> tuple[np.ndarray, int, int]:
    batch = np.repeat(body[None, :], n + 1, axis=0)
    permutable = [(indices, body[indices]) for indices in groups if len(indices) >= 2]
    attempts = 0
    worst = 0
    for candidate in batch[1:]:
        for attempt in range(1, PROPOSALS + 1):
            for indices, values in permutable:
                candidate[indices] = rng.permutation(values)
            if np.all(candidate[1:] != candidate[:-1]):
                break
        else:
            raise RuntimeError("row/orientation proposal cap")
        attempts += attempt
        worst = max(worst, attempt)
    return batch, attempts, worst


def peer_gap(scores: np.ndarray, winner: np.ndarray) -> np.ndarray:
    residual = scores[..., 0] - scores[..., 1]
    result = np.full(len(scores), np.inf)
    for panel in np.unique(winner[winner >= 0]):
        selected = np.flatnonzero(winner == panel)
        others = [p for p in range(residual.shape[-1]) if p != panel]
        peers = np.nanmedian(residual[selected][:, :, others], axis=-1)
        result[selected] = (residual[selected, :, panel] - peers).max(axis=-1)
    return result


def compare(scores: np.ndarray, exposures: np.ndarray, minimum: int = 20) -> dict:
    _, winner, raw = select(scores, exposures, minimum)
    hits = {}
    observed = {}
    for stat, series in zip(STATISTICS, (raw, peer_gap(scores, winner))):
        observed[stat] = float(series[0]) if np.isfinite(series[0]) else None
        hits[stat] = (int(np.sum(series[1:] <= series[0] + TOLERANCE))
                      if winner[0] >= 0 else None)
    return {"winner": name_of(winner[0]), "hits": hits,
            "observed": observed, "reference_candidates": int(np.count_nonzero(winner[1:] >= 0))}


def run() -> None:
    start = perf_counter()
    layouts = load()
    strata = [physical_strata(layout) for layout in layouts]
    eligible = [i for i, panel in enumerate(layouts) if min(map(len, panel.edges)) >= 20]
    assert len(eligible) == 6
    total_width = sum(len(panel.body) for panel in layouts)
    CACHE.mkdir(parents=True, exist_ok=True)
    pack_path = CACHE / "peer_gap_packets.npy"
    score_path = CACHE / "peer_gap_scores.npy"
    packets = np.lib.format.open_memmap(
        pack_path, "w+", dtype=np.uint8,
        shape=(len(ARMS), CASES, len(NULLS), REFERENCES + 1, total_width))
    numeric = np.lib.format.open_memmap(
        score_path, "w+", dtype=float,
        shape=(len(ARMS), CASES, len(NULLS), REFERENCES + 1, 2, len(NAMES), 2))
    case_records = []
    proposal_counts = Counter()
    longest_draw = Counter()
    for arm, name in enumerate(ARMS):
        targets = starts(eligible, arm, CASES, stream=11)
        for i, target in enumerate(targets):
            case = 1000 + i
            bodies, settings = plant(layouts, arm, case, target)
            record = {"arm": name, "case": case, "target": name_of(target), "settings": settings}
            for null, label in enumerate(NULLS):
                batches = []
                for p, (body, layout, groups) in enumerate(zip(bodies, layouts, strata)):
                    rng = seeded(12, arm, case, p, null)
                    if label == "panel":
                        batch, attempts, worst = shuffle_panel(body, ~layout.masked, rng)
                    else:
                        batch, attempts, worst = shuffle_strata(body, groups, rng)
                    batches.append(batch)
                    proposal_counts[label] += attempts
                    longest_draw[label] = max(longest_draw[label], worst)
                packets[arm, i, null] = np.concatenate(batches, axis=1)
                scores, exposures = score(batches, layouts)
                numeric[arm, i, null] = scores
                record[label] = compare(scores, exposures)
            assert record[NULLS[0]]["winner"] == record[NULLS[1]]["winner"]
            assert record[NULLS[0]]["observed"] == record[NULLS[1]]["observed"]
            case_records.append(record)
    packets.flush()
    numeric.flush()
    summary = {}
    for null in NULLS:
        summary[null] = {}
        for statistic in STATISTICS:
            summary[null][statistic] = {}
            for arm in ARMS:
                rows = [r for r in case_records if r["arm"] == arm]
                selected = [r for r in rows if r[null]["winner"] is not None]
                detected = [r for r in selected if r[null]["hits"][statistic] <= 9]
                summary[null][statistic][arm] = {
                    "selected": len(selected), "calls": len(detected),
                    "target_selections": sum(r[null]["winner"] == r["target"] for r in selected),
                    "target_calls": sum(r[null]["winner"] == r["target"] for r in detected),
                }
    receipt = {"summary": summary, "case_records": case_records,
               "proposal_counts": dict(proposal_counts), "longest_draw": dict(longest_draw),
               "bulk": {path.name: {"bytes": path.stat().st_size, "sha256": digest(path)}
                        for path in (pack_path, score_path)},
               "seconds": perf_counter() - start}
    write_json(RESULTS / "peer_gap.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("summary", "proposal_counts", "longest_draw", "seconds")}, sort_keys=True))


if __name__ == "__main__":
    run()
