#!/usr/bin/env python3
"""Frozen W303 registration, selector and panel-wide conditional null."""

import csv
import hashlib
import json
import random
import subprocess
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations
from pathlib import Path
from runpy import run_path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W303"
GENERATED = ROOT / "generated/work_W303"
CSV = ROOT / "data/derived/trigrams.csv"
MESSAGES = ROOT / "data/derived/messages.json"
TRAIN = ("P03", "P06", "P07", "P08")
HOLD = ("P01", "P02", "P09", "P18")
RAW_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SHORT_NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
DRAWS = 399


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(path, data):
    path.write_text(json.dumps(data, sort_keys=True, indent=2) + "\n")


def digest(data):
    encoded = json.dumps(data, sort_keys=True, separators=(",", ":")).encode()
    return hashlib.sha256(encoded).hexdigest()


def read_rows(selected=TRAIN + HOLD):
    atlas = run_path(str(ROOT / "scripts/work/W074/replay.py"))["read_atlas_columns"]()
    return {row: (source, target) for row, source, target in atlas if selected is None or row in selected}


def read_csv():
    values = {name: [] for name in RAW_NAMES}
    orientations = {name: [] for name in RAW_NAMES}
    frames = {}
    with CSV.open(newline="") as stream:
        for record in csv.DictReader(stream):
            name = record["message"]
            n = int(record["index"])
            label = int(record["value"])
            assert int(record["digits_base5"], 5) == label
            if n == 0:
                assert name not in frames
                frames[name] = label
                continue
            assert n == len(values[name]) + 1
            values[name].append(label)
            orientations[name].append(("up", "down").index(record["type"]))
    assert len(frames) == 9
    assert sum(map(len, values.values())) == 1027
    return tuple(
        {short: tuple(signals[raw]) for short, raw in zip(SHORT_NAMES, RAW_NAMES)}
        for signals in (values, orientations)
    )


def digits(label):
    return label // 25, label // 5 % 5, label % 5


def label_of(pupils):
    a, b, c = pupils
    return 25 * a + 5 * b + c


def edit_rule(predicted, observed):
    before, after = digits(predicted), digits(observed)
    changes = [(i, left, right) for i, (left, right) in enumerate(zip(before, after)) if left != right]
    return changes[0] if len(changes) == 1 else None


def local_flanks(row, lengths, width=4):
    (source, s0, s1), (target, t0, t1) = row
    for side, base_s, base_t, offsets in (
        ("left", s0, t0, range(-width, 0)),
        ("right", s1, t1, range(width)),
    ):
        for offset in offsets:
            left, right = (source, base_s + offset), (target, base_t + offset)
            if 24 <= left[1] < lengths[source] and 24 <= right[1] < lengths[target]:
                yield side, offset, left, right


def core_cells(legs):
    return {(panel, i) for panel, start, end in legs for i in range(start, end)}


def geometry(rows, lengths, width=4, hold_width=None, train=TRAIN, hold=HOLD):
    hold_width = width if hold_width is None else hold_width
    flanks = {row: tuple(local_flanks(rows[row], lengths, width if row in train else hold_width))
              for row in rows}
    forbidden = set()
    for row in train:
        forbidden.update(core_cells(rows[row]))
        forbidden.update(endpoint for loc in flanks[row] for endpoint in loc[2:])
    kept, removed = {}, {}
    for split in (train, hold):
        seen = {}
        for row in split:
            kept[row], removed[row] = [], []
            for loc in flanks[row]:
                pair = tuple(sorted(loc[2:]))
                if split == hold and forbidden.intersection(pair):
                    removed[row].append((loc, "training_overlap"))
                elif pair in seen:
                    removed[row].append((loc, f"duplicate_of_{seen[pair]}"))
                else:
                    kept[row].append(loc)
                    seen[pair] = row
    return kept, removed


def charts(panels, rows):
    result = {}
    for row, ((source, s0, s1), (target, t0, t1)) in rows.items():
        first, second = panels[source][s0:s1], panels[target][t0:t1]
        assert len(first) == len(second) == s1 - s0 == t1 - t0
        chart = dict(zip(first, second))
        assert len(chart) == len(set(second))
        assert tuple(chart[x] for x in first) == tuple(second)
        result[row] = chart
    return result


def disjoint_pairs(rows, hold=HOLD):
    panels = {row: {leg[0] for leg in rows[row]} for row in hold}
    return tuple(
        (left, right) for left, right in combinations(hold, 2)
        if panels[left].isdisjoint(panels[right])
    )


@dataclass
class Screen:
    rows: dict
    kept: dict
    removed: dict
    pairs: tuple
    train: tuple = TRAIN
    hold: tuple = HOLD

    @classmethod
    def build(cls, rows, panels, width=4, hold_width=None, train=TRAIN, hold=HOLD):
        kept, removed = geometry(rows, {p: len(sequence) for p, sequence in panels.items()},
                                 width, hold_width, train, hold)
        return cls(rows, kept, removed, disjoint_pairs(rows, hold), train, hold)

    def observe(self, panels):
        chart = charts(panels, self.rows)
        comparisons = {}
        for row, locations in self.kept.items():
            observations = []
            for side, offset, left, right in locations:
                source = panels[left[0]][left[1]]
                observed = panels[right[0]][right[1]]
                predicted = chart[row].get(source)
                rule = edit_rule(predicted, observed) if predicted is not None else None
                observations.append((side, offset, left, right, source, predicted, observed, rule))
            comparisons[row] = observations
        return comparisons

    def support(self, panels):
        chart = charts(panels, self.rows)
        counts = {
            row: sum(panels[left[0]][left[1]] in chart[row]
                     for _, _, left, _ in self.kept[row])
            for row in self.train + self.hold
        }
        pairs = [(a, b) for a, b in self.pairs if counts[a] and counts[b]]
        total = sum(counts[row] for row in self.hold)
        return {"counts": counts, "holdout_total": total, "eligible_pairs": pairs,
                "pass": total >= 8 and bool(pairs)}

    def score(self, panels, details=False):
        comparisons = self.observe(panels)
        counts = Counter(
            obs[-1] for row in self.train for obs in comparisons[row] if obs[-1] is not None
        )
        rule = min(counts, key=lambda rule: (-counts[rule], rule), default=None)
        hits = tuple(
            sum(rule is not None and obs[-1] == rule for obs in comparisons[row]) for row in self.hold
        )
        by_row = dict(zip(self.hold, hits))
        disjoint = [(a, b) for a, b in self.pairs if by_row[a] and by_row[b]]
        score = sum(hits) if disjoint else 0
        short = (rule, counts[rule], hits, score)
        if not details:
            return short
        return {
            "comparisons": comparisons,
            "train_rules": sorted(counts.items()),
            "selected": short,
            "positive_pairs": disjoint,
            "support": self.support(panels),
        }


def blocks(panels, orientations, rows):
    fixed = defaultdict(set)
    target_panels = {row[1][0] for row in rows.values()}
    for panel, i in core_cells(leg for pair in rows.values() for leg in pair):
        if panel in target_panels:
            fixed[panel].add(panels[panel][i])
    groups = {}
    for panel in sorted(target_panels):
        up, down = (
            Counter(label for label, orientation in zip(panels[panel], orientations[panel])
                    if orientation == i) for i in (0, 1)
        )
        strata = defaultdict(list)
        for label in sorted((up.keys() | down.keys()) - fixed[panel]):
            strata[up[label], down[label]].append(label)
        groups[panel] = tuple(tuple(labels) for _, labels in sorted(strata.items()) if len(labels) > 1)
    return groups


def shuffle(panels, groups, rng):
    altered = panels.copy()
    for panel, strata in groups.items():
        translate = {}
        for labels in strata:
            destinations = list(labels)
            rng.shuffle(destinations)
            translate.update(zip(labels, destinations))
        altered[panel] = tuple(translate.get(label, label) for label in panels[panel])
    return altered


def null_draws(test, panels, groups, seed):
    rng = random.Random(seed)
    return [test.score(shuffle(panels, groups, rng)) for _ in range(DRAWS)]


def rank(observed, draws):
    conserv = 1 + sum(record[-1] >= observed[-1] for record in draws)
    scores = Counter(record[-1] for record in draws)
    mobile = len(scores.keys() | {observed[-1]}) > 1
    return {
        "draws": len(draws), "digest": digest(draws), "histogram": scores,
        "numerator": conserv, "denominator": 1 + len(draws),
        "sample_proves_mobility": mobile,
        "inclusive_tail_if_sample_mobile": conserv / (1 + len(draws)) if mobile else None,
    }


def core_protected_certificate(test, panels, groups, detailed):
    """Certify zero if no single rule can appear in two disjoint holdout rows."""
    destinations = {
        (panel, source): labels for panel, strata in groups.items()
        for labels in strata for source in labels
    }
    possible_rules = {}
    for row in test.hold:
        attainable = set()
        for _, _, _, right, _, predicted, observed, _ in detailed["comparisons"][row]:
            if predicted is None:
                continue
            for other in destinations.get((right[0], observed), (observed,)):
                rule = edit_rule(predicted, other)
                if rule is not None:
                    attainable.add(rule)
        possible_rules[row] = attainable
    shared = [(a, b, sorted(possible_rules[a] & possible_rules[b])) for a, b in test.pairs]
    always_zero = not any(rules for _, _, rules in shared)
    return {
        "feasible_hit_rules_per_row_upper_bound": {r: sorted(rs) for r, rs in possible_rules.items()},
        "shared_rules_on_disjoint_rows_upper_bound": shared,
        "exact_scores_if_certified": [0] if always_zero else None,
    }


def run_eye():
    started, tick = stamp(), perf_counter()
    calibration = json.loads((OUT / "plants.json").read_text())
    assert len(calibration["pairs"]) == 24
    panels, orientation = read_csv()
    test = Screen.build(read_rows(), panels)
    groups = blocks(panels, orientation, test.rows)
    observed = test.score(panels, details=True)
    draws = null_draws(test, panels, groups, 3035000)
    certificate = core_protected_certificate(test, panels, groups, observed)
    if certificate["exact_scores_if_certified"] == [0]:
        assert observed["selected"][-1] == 0 and {item[-1] for item in draws} == {0}
    result = {
        "started_utc": started, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
        "csv_sha256": hashlib.sha256(CSV.read_bytes()).hexdigest(),
        "geometry": {"kept": test.kept, "removed": test.removed, "disjoint_pairs": test.pairs},
        "observation": observed, "blocks": groups, "null": rank(observed["selected"], draws),
        "zero_certificate": certificate,
        "calibration_passed": calibration["passed"],
    }
    save(OUT / "eye.json", result)
    print(json.dumps({key: result[key] for key in ("null", "zero_certificate", "wall_seconds")}))
    print(json.dumps({key: observed[key] for key in ("train_rules", "selected", "support")}))


if __name__ == "__main__":
    run_eye()
