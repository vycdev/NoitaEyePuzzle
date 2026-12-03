#!/usr/bin/env python3
"""Audit the historical occurrence bounds at 18 fixed Eye passage anchors."""

import argparse
import csv
import hashlib
import io
import json
import random
import sys
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import cache
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES


CSV_PATH = ROOT / "data/derived/trigrams.csv"
PANEL_NAMES = {name: name[0].upper() + name[-1] for name in NAMES}
NULL_DRAWS = 199
NULL_SEED = 4102159
SHUFFLE_CAP = 1_000

# Atlas body starts (CSV starts minus one), fixed in passage order.
ATLAS_ROWS = (
    ("E1", 52, "E2", 64, 25),
    ("W1", 61, "E2", 36, 25),
    ("W1", 28, "E2", 33, 28),
    ("W1", 59, "E2", 69, 27),
    ("W1", 31, "E2", 71, 25),
    ("E3", 62, "E4", 71, 28),
    ("E3", 62, "W4", 74, 28),
    ("E3", 62, "E5", 72, 28),
    ("E4", 67, "W4", 70, 34),
    ("E4", 81, "W4", 84, 26),
    ("E4", 56, "E5", 57, 33),
    ("E4", 67, "E5", 68, 30),
    ("E4", 70, "E5", 71, 28),
    ("E4", 71, "E5", 72, 28),
    ("W4", 67, "E5", 65, 33),
    ("W4", 73, "E5", 71, 28),
    ("W4", 74, "E5", 72, 28),
    ("W4", 33, "E5", 32, 33),
)


@dataclass(frozen=True)
class Anchor:
    name: str
    panel: str
    start: int
    width: int

    @property
    def occurrence(self):
        return (self.panel, self.start, self.width)


@dataclass
class Hits:
    historical_trials: int
    corrected_trials: int
    historical: set
    corrected: set


def load_panels(raw):
    panels = {panel: [] for panel in PANEL_NAMES.values()}
    for row in csv.DictReader(io.StringIO(raw.decode("utf-8"))):
        values = panels[PANEL_NAMES[row["message"]]]
        value = int(row["value"])
        assert int(row["index"]) == len(values)
        assert 0 <= value < 83 and value == int(row["digits_base5"], 5)
        values.append(value)
    assert all(values for values in panels.values())
    return {panel: tuple(values) for panel, values in panels.items()}


def signature(values):
    counts = Counter(values)
    repeated = dict.fromkeys(value for value in values if counts[value] > 1)
    letters = {value: chr(ord("A") + i) for i, value in enumerate(repeated)}
    return "".join(letters.get(value, ".") for value in values)


def scan(panels, anchors):
    @cache
    def signature_at(panel, start, width):
        return signature(panels[panel][start:start + width])

    order = tuple(panels)
    results = {}
    for anchor in anchors:
        width = anchor.width
        pattern = signature_at(*anchor.occurrence)
        cutoff = len(panels[anchor.panel]) - width
        hits = Hits(0, 0, set(), set())
        for panel in order[order.index(anchor.panel):]:
            lower = anchor.start if panel == anchor.panel else 0
            legal_stop = len(panels[panel]) - width + 1
            historical = range(lower, min(cutoff, legal_stop))
            corrected = range(lower, legal_stop)
            hits.historical_trials += len(historical)
            hits.corrected_trials += len(corrected)
            for start in corrected:
                occurrence = (panel, start, width)
                if signature_at(*occurrence) == pattern:
                    hits.corrected.add(occurrence)
                    if start in historical:
                        hits.historical.add(occurrence)
        results[anchor.name] = hits
    return results


def replay_map(source, target):
    forward = dict(zip(source, target))
    inverse = dict(zip(target, source))
    if (tuple(forward[value] for value in source) == target
            and tuple(inverse[value] for value in target) == source):
        return sorted(forward.items())
    return None


def direct_scan(panels, anchors):
    """Independent start loop using equality of every pair of offsets."""
    results = {}
    for anchor in anchors:
        source = panels[anchor.panel][anchor.start:anchor.start + anchor.width]
        kernel = [(i, j, source[i] == source[j])
                  for i, j in combinations(range(len(source)), 2)]
        hits = Hits(0, 0, set(), set())
        reached_anchor = False
        for panel, values in panels.items():
            if panel == anchor.panel:
                reached_anchor = True
            if not reached_anchor:
                continue
            start = anchor.start if panel == anchor.panel else 0
            while start + len(source) <= len(values):
                hits.corrected_trials += 1
                historical = start + len(source) < len(panels[anchor.panel])
                hits.historical_trials += historical
                if all((values[start + i] == values[start + j]) == equal
                       for i, j, equal in kernel):
                    target = values[start:start + len(source)]
                    assert replay_map(source, target) is not None
                    occurrence = (panel, start, len(source))
                    hits.corrected.add(occurrence)
                    if historical:
                        hits.historical.add(occurrence)
                start += 1
        results[anchor.name] = hits
    return results


def controls():
    panels = {
        "anchor": (70, 1, 2, 3, 1, 2, 71, 72),
        "terminal": (60, 61, 62, 4, 5, 6, 4, 5),
        "longer": (50, 51, 52, 53, 4, 5, 6, 4, 5, 54),
        "wrong": (40, 41, 42, 7, 8, 9, 7, 10),
        "short": (30, 31, 32, 33, 34, 35),
    }
    anchor = Anchor("plant", "anchor", 1, 5)
    assert signature(panels["anchor"][1:6]) == "AB.AB"
    hits = scan(panels, [anchor])
    assert hits == direct_scan(panels, [anchor])
    baseline = {anchor.occurrence}
    gains = {("terminal", 3, 5), ("longer", 4, 5)}
    assert hits[anchor.name] == Hits(13, 19, baseline, baseline | gains)
    assert replay_map(panels["anchor"][1:6], panels["wrong"][3:8]) is None
    assert replay_map(panels["anchor"][1:6], panels["terminal"][3:8]) == [
        (1, 4), (2, 5), (3, 6)
    ]

    terminal_panel = {"terminal": (70, 1, 2, 3, 1, 2)}
    terminal_anchor = Anchor("own_end", "terminal", 1, 5)
    own_end = scan(terminal_panel, [terminal_anchor])
    assert own_end == direct_scan(terminal_panel, [terminal_anchor])
    assert own_end[terminal_anchor.name] == Hits(0, 1, set(), {terminal_anchor.occurrence})
    return {
        "plant_signature": "AB.AB",
        "historical_trials": hits[anchor.name].historical_trials,
        "corrected_trials": hits[anchor.name].corrected_trials,
        "gains": sorted(gains),
        "wrong_repeat_rejected": True,
        "same_panel_terminal_recovered": True,
        "independent_agreement": True,
    }


def registered_values(panels, anchors, targets):
    patterns = {}
    for anchor in anchors:
        source = panels[anchor.panel][anchor.start:anchor.start + anchor.width]
        panel, start, width = targets[anchor.name]
        target = panels[panel][start:start + width]
        assert len(source) == len(target) == anchor.width
        assert signature(source) == signature(target)
        patterns[anchor.name] = signature(source)
    return patterns


def gain_sets(hits):
    historical = set.union(*(row.historical for row in hits.values()))
    corrected = set.union(*(row.corrected for row in hits.values()))
    row_gains = set.union(*(row.corrected - row.historical for row in hits.values()))
    return historical, corrected, row_gains


def gain_records(panels, anchors, hits, registered, gains):
    records = []
    for panel, start, width in sorted(gains):
        target = panels[panel][start:start + width]
        pattern = signature(target)
        references = []
        for anchor in anchors:
            row = hits[anchor.name]
            if (panel, start, width) not in row.corrected - row.historical:
                continue
            source = panels[anchor.panel][anchor.start:anchor.start + width]
            references.append({
                "anchor": anchor.name,
                "anchor_occurrence": anchor.occurrence,
                "historical_exclusive_stop": len(panels[anchor.panel]) - width,
                "map": replay_map(source, target),
            })
        records.append({
            "occurrence": (panel, start, width),
            "terminal": start + width == len(panels[panel]),
            "signature": pattern,
            "repeated_labels": len(set(pattern) - {"."}),
            "registered": (panel, start, width) in registered,
            "anchor_references": references,
            "values": target,
        })
    return records


def null_results(panels, anchors, registered, observed):
    locked = {panel: {0} for panel in panels}
    for panel, start, width in registered:
        locked[panel].update(range(start, start + width))
    positions = {panel: sorted(set(range(len(values))) - locked[panel])
                 for panel, values in panels.items()}
    rng = random.Random(NULL_SEED)
    scores = []
    total_attempts = Counter()
    max_attempts = Counter()
    for draw in range(NULL_DRAWS):
        shuffled = {}
        for panel, values in panels.items():
            free = positions[panel]
            pool = [values[i] for i in free]
            for attempt in range(1, SHUFFLE_CAP + 1):
                rng.shuffle(pool)
                candidate = list(values)
                for i, value in zip(free, pool):
                    candidate[i] = value
                if all(a != b for a, b in zip(candidate, candidate[1:])):
                    shuffled[panel] = tuple(candidate)
                    total_attempts[panel] += attempt
                    max_attempts[panel] = max(max_attempts[panel], attempt)
                    assert Counter(candidate) == Counter(values)
                    assert all(candidate[i] == values[i] for i in locked[panel])
                    break
            else:
                return {"status": "UNKNOWN", "completed_draws": draw, "capped_panel": panel}
        historical, corrected, _ = gain_sets(scan(shuffled, anchors))
        gains = corrected - historical - registered
        scores.append(sum(
            sum(count > 1 for count in Counter(shuffled[panel][start:start + width]).values()) >= 2
            for panel, start, width in gains
        ))
    exceedances = sum(score >= observed for score in scores)
    return {
        "status": "complete",
        "completed_draws": NULL_DRAWS,
        "seed": NULL_SEED,
        "shuffle_cap": SHUFFLE_CAP,
        "locked_positions": {panel: len(indices) for panel, indices in locked.items()},
        "total_attempts": dict(total_attempts),
        "max_attempts": dict(max_attempts),
        "scores": dict(sorted(Counter(scores).items())),
        "at_least_observed": exceedances,
        "inclusive_add_one_tail": (exceedances + 1) / (NULL_DRAWS + 1),
    }


def audit(control_results):
    raw = CSV_PATH.read_bytes()
    panels = load_panels(raw)
    anchors = []
    targets = {}
    for i, (panel, start, target, target_start, width) in enumerate(ATLAS_ROWS, 1):
        name = f"P{i:02d}"
        anchors.append(Anchor(name, panel, start + 1, width))
        targets[name] = (target, target_start + 1, width)
    registered = {anchor.occurrence for anchor in anchors} | set(targets.values())
    patterns = registered_values(panels, anchors, targets)
    hits = scan(panels, anchors)
    assert hits == direct_scan(panels, anchors)
    for anchor in anchors:
        assert {anchor.occurrence, targets[anchor.name]} <= hits[anchor.name].corrected

    historical, corrected, row_gains = gain_sets(hits)
    net_gains = corrected - historical
    records = gain_records(panels, anchors, hits, registered, row_gains)
    new_score = sum(
        row["occurrence"] in net_gains and not row["registered"]
        and row["repeated_labels"] >= 2
        and all(ref["map"] is not None for ref in row["anchor_references"])
        for row in records
    )
    signature_rows = defaultdict(list)
    for name, pattern in patterns.items():
        signature_rows[pattern].append(name)
    return {
        "source": "data/derived/trigrams.csv",
        "csv_sha256": hashlib.sha256(raw).hexdigest(),
        "panel_lengths": {panel: len(values) for panel, values in panels.items()},
        "coordinates": "zero-based CSV index including marker; occurrence is panel, start, width",
        "controls": control_results,
        "independent_agreement": True,
        "menu": {
            "registry_rows": len(anchors),
            "distinct_signatures": len(signature_rows),
            "registered_occurrences": len(registered),
            "historical_legal_trials": sum(row.historical_trials for row in hits.values()),
            "corrected_legal_trials": sum(row.corrected_trials for row in hits.values()),
        },
        "counts": {
            "historical_row_hits": sum(len(row.historical) for row in hits.values()),
            "corrected_row_hits": sum(len(row.corrected) for row in hits.values()),
            "historical_physical_hits": len(historical),
            "corrected_physical_hits": len(corrected),
            "per_row_gain_union": len(row_gains),
            "net_physical_gains": len(net_gains),
            "net_registered_gains": len(net_gains & registered),
            "net_atlas_new_gains": len(net_gains - registered),
            "net_gain_signatures": len({record["signature"] for record in records
                                        if record["occurrence"] in net_gains}),
            "atlas_new_full_bijections_with_two_repeated_labels": new_score,
        },
        "gains_by_signature": {
            pattern: [row["occurrence"] for row in records if row["signature"] == pattern
                      and row["occurrence"] in net_gains]
            for pattern in signature_rows
        },
        "gain_records": records,
        "net_gains": sorted(net_gains),
        "registry": {
            anchor.name: {
                "anchor": anchor.occurrence,
                "registered_target": targets[anchor.name],
                "signature": patterns[anchor.name],
                "historical_legal_trials": hits[anchor.name].historical_trials,
                "corrected_legal_trials": hits[anchor.name].corrected_trials,
                "historical_hits": sorted(hits[anchor.name].historical),
                "corrected_hits": sorted(hits[anchor.name].corrected),
            }
            for anchor in anchors
        },
        "null": null_results(panels, anchors, registered, new_score),
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    control_results = controls()
    result = control_results if args.controls_only else audit(control_results)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
