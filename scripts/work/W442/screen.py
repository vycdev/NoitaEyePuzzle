"""W442's frozen geometry, composition-centering and conditional screen."""

import argparse
import hashlib
import json
import math
import random
import sys
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from fractions import Fraction
from itertools import product
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
MESSAGES = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
RESULTS = ROOT / "results/work/W442"
NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
DRAWS = 1999
CASES = 24
DIGITS = tuple((v // 25, v // 5 % 5, v % 5) for v in range(125))
MATCH = tuple(tuple(a[d] == b[e] for a, b in product(DIGITS, repeat=2))
              for d, e in product(range(3), repeat=2))

sys.path.insert(0, str(ROOT / "scripts"))
from corpus import triangles


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def write(name, report, started):
    report["seconds"] = time.perf_counter() - started
    (RESULTS / f"{name}.json").write_text(json.dumps(report, indent=2) + "\n")
    print(f"{name}: {report['seconds']:.3f}s", flush=True)


@dataclass
class Panel:
    name: str
    labels: list
    protected: set
    buckets: list
    contacts: list
    geometry_counts: dict
    buckets_at: dict

    def trials(self, rng, stats):
        """Draw exactly uniform legal panels by rejecting whole proposals."""
        variable = [(ix, [self.labels[i] for i in ix]) for ix in self.buckets if len(ix) > 1]
        while True:
            while True:
                stats[0] += 1
                tape = self.labels.copy()
                for ix, values in variable:
                    proposal = values.copy()
                    rng.shuffle(proposal)
                    for i, v in zip(ix, proposal):
                        tape[i] = v
                if all(a != b for a, b in zip(tape, tape[1:])):
                    break
            stats[1] += 1
            yield tape

    def expectations(self):
        return [tuple(agreement_expectation(self, a, b, roles)
                      if roles is not None else None for roles in ranks)
                for a, b, _, ranks in self.contacts]

    def count(self, tape):
        counts = [0, 0, 0]
        for a, b, _, ranks in self.contacts:
            key = 125 * tape[a] + tape[b]
            for rank, roles in enumerate(ranks):
                if roles is not None:
                    left, right = roles
                    counts[rank] += MATCH[3 * left + right][key]
        return counts


def short(name):
    return name[0].upper() + name[-1]


def atlas_mask(messages):
    core = defaultdict(set)
    atlas = json.loads(ATLAS.read_bytes())["rows"]
    assert len(atlas) == 18 and len({row["id"] for row in atlas}) == 18
    values = {short(name): message["values"][1:] for name, message in messages.items()}
    for row in atlas:
        legs = []
        for name, (start, end) in zip(row["bodies"], row["coordinates"]):
            assert end - start == row["length"] and 0 <= start < end <= len(values[name])
            core[name].update(range(start + 1, end + 1))
            legs.append(values[name][start:end])
        assert sorted(set(zip(*legs))) == [tuple(pair) for pair in row["forward_map"]]
    return core


def coordinate(row, col):
    return 2 * col + row % 2, 2 * row


def distances(points, center):
    return tuple(sum((3 * p - c) ** 2 for p, c in zip(point, center)) for point in points)


def ranks_between(points_a, points_b, center_a, center_b):
    da = distances(points_a, center_b)
    db = distances(points_b, center_a)
    selectors = tuple(sorted(range(3), key=d.__getitem__) for d in (da, db))
    ranks = tuple((i, j) if da.count(da[i]) == db.count(db[j]) == 1 else None
                  for i, j in zip(*selectors))
    return ranks


def make_panel(name, trigrams, core):
    labels = [t["value"] for t in trigrams]
    assert all(a != b for a, b in zip(labels, labels[1:])), name
    protected = set(range(min(25, len(labels)))) | core
    by_row = defaultdict(list)
    by_bucket = defaultdict(list)
    for t in trigrams:
        i, row, kind = t["index"], t["row_pair"], t["type"]
        points = tuple(coordinate(*rc) for rc in t["coordinates"])
        center = tuple(map(sum, zip(*points)))
        by_row[row].append((center, i, kind, points))
        if i not in protected:
            by_bucket[row, kind].append(i)
    order = sorted(by_bucket, key=lambda x: (x[0], x[1] == "down"))
    buckets = [by_bucket[key] for key in order]
    buckets_at = {i: ix for ix in buckets for i in ix}
    geometry_counts = Counter()
    contacts = []
    for row, tiles in by_row.items():
        ordered = sorted(tiles)
        for (center_a, a, kind_a, pa), (center_b, b, kind_b, pb) in zip(ordered, ordered[1:]):
            geometry_counts["all_native"] += 1
            assert center_a[0] < center_b[0] and b == a + 1 and kind_a != kind_b
            ranks = ranks_between(pa, pb, center_a, center_b)
            if ranks[0] is None:
                geometry_counts["nearest_tied"] += 1
                continue
            if a in protected or b in protected:
                geometry_counts["protected_endpoint"] += 1
                continue
            assert labels[a] != labels[b]
            geometry_counts["included"] += 1
            if any(r is None for r in ranks):
                geometry_counts["later_tied"] += 1
            contacts.append((a, b, kind_a, ranks))
    return Panel(name, labels, protected, buckets, contacts, dict(geometry_counts), buckets_at)


def load():
    messages = json.loads(MESSAGES.read_bytes())["messages"]
    core = atlas_mask(messages)
    panels = []
    for name in NAMES:
        body = messages[name]
        physical = triangles(body["rows"])
        assert physical == body["trigrams"]
        assert [t["value"] for t in physical] == body["values"]
        panels.append(make_panel(short(name), physical, core[short(name)]))
    return panels


def agreement_expectation(panel, a, b, roles):
    left = Counter(panel.labels[i] for i in panel.buckets_at[a])
    right = Counter(panel.labels[i] for i in panel.buckets_at[b])
    d, e = roles
    agree = sum(mx * my for x, mx in left.items() for y, my in right.items()
                if x != y and DIGITS[x][d] == DIGITS[y][e])
    different = sum(left.values()) * sum(right.values()) - sum(mx * right[x] for x, mx in left.items())
    return Fraction(agree, different)


def aggregate(rows):
    return [sum(c) for c in zip(*rows)]


@dataclass
class Rule:
    expected: list
    exposures: list

    def __post_init__(self):
        # Each score is scaled by the same positive integer within its group.
        self.offset = []
        self.multiplier = []
        for expected, n in zip(self.expected, self.exposures):
            assert all(n)
            base = math.lcm(*(x.denominator * k for x, k in zip(expected, n)))
            self.offset.append([int(base * x / k) for x, k in zip(expected, n)])
            self.multiplier.append([base // k for k in n])

    def pick(self, early, late):
        scores = [total * multiplier - offset
                  for total, multiplier, offset in zip(early, self.multiplier[0], self.offset[0])]
        selected = max(range(3), key=scores.__getitem__)
        transferred = late[selected] * self.multiplier[1][selected] - self.offset[1][selected]
        return selected, scores[selected], transferred

    def score(self, counts):
        return [[float((k - mu) / n) for k, mu, n in zip(row, exp, count)]
                for row, exp, count in zip(counts, self.expected, self.exposures)]


def groups(panels):
    return panels[:6], panels[6:]


def make_rule(panels):
    all_expected = []
    all_exposures = []
    for split in groups(panels):
        rows = [r for p in split for r in p.expectations()]
        all_expected.append([sum(x for x in col if x is not None) for col in zip(*rows)])
        all_exposures.append([sum(x is not None for x in col) for col in zip(*rows)])
    return Rule(all_expected, all_exposures)


def count_tapes(panels, tapes):
    by_panel = [p.count(tape) for p, tape in zip(panels, tapes)]
    return [aggregate(row) for row in groups(by_panel)]


def sample_result(panels, rule, seeds, cases):
    # All real and synthetic tapes share the same fixed composition and mask.
    observed = [count_tapes(panels, tapes) for tapes in cases]
    picked = [rule.pick(*counts) for counts in observed]
    for seed, counts, (rank, a, b) in zip(seeds, observed, picked):
        rng = random.Random(seed)
        stats = [[0, 0] for _ in panels]
        iters = [p.trials(rng, stat) for p, stat in zip(panels, stats)]
        by_rank = Counter()
        by_transfer = Counter()
        transfer_hits = 0
        joint_hits = 0
        sums = [[0, 0, 0], [0, 0, 0]]
        digest = hashlib.sha256()
        for _ in range(DRAWS):
            totals = count_tapes(panels, [next(stream) for stream in iters])
            for group, row in enumerate(totals):
                for i, count in enumerate(row):
                    sums[group][i] += count
                    digest.update(count.to_bytes(2, "little"))
            r, aa, bb = rule.pick(*totals)
            by_rank[r + 1] += 1
            by_transfer[r + 1, totals[1][r]] += 1
            transfer_hits += bb >= b
            joint_hits += (aa > 0 and bb >= b)
        p = Fraction(transfer_hits + 1, DRAWS + 1)
        yield {
            "seed": seed, "selected_rank": rank + 1, "counts": counts,
            "excess_rates": rule.score(counts), "hits": transfer_hits,
            "joint_hits_diagnostic": joint_hits, "inclusive_tail": float(p),
            "call": a > 0 and b > 0 and p <= Fraction(1, 20),
            "proposed_accepted_by_panel": stats, "selected_rank_histogram": dict(sorted(by_rank.items())),
            "selected_transfer_histogram": [[r, count, n] for (r, count), n in sorted(by_transfer.items())],
            "null_sum_counts": sums, "draw_count_sha256": digest.hexdigest(),
        }


def twins(panels, seed):
    rng = random.Random(seed)
    positives, controls, gains, draw_choices = [], [], [], []
    for p in panels:
        stats = [0, 0]
        it = p.trials(rng, stats)
        candidates = [next(it) for _ in range(16)]
        first = [p.count(t)[0] for t in candidates]
        peak = max(range(16), key=first.__getitem__)
        positives.append(candidates[peak])
        controls.append(next(it))
        gains.append(first)
        draw_choices.append([peak, stats[0]])
    return positives, controls, gains, draw_choices


def panel_receipt(panel):
    tape = panel.labels
    out = []
    for (a, b, kind, ranks), expected in zip(panel.contacts, panel.expectations()):
        out.append([a, b, kind, ranks, [tape[a], tape[b]],
                    [None if x is None else str(x) for x in expected]])
    return {"panel": panel.name, "raw_cells": len(tape), "protected_cells": sorted(panel.protected),
            "free_buckets": panel.buckets, "geometry": panel.geometry_counts, "contacts": out,
            "counts": panel.count(tape)}


def run(args):
    started = time.perf_counter()
    panels = load()
    rule = make_rule(panels)
    meta = {"utc": args.utc, "draws_per_packet": DRAWS, "menu_size": 3,
            "expected_counts": [[str(v) for v in col] for col in rule.expected],
            "exposures": rule.exposures,
            "inputs_sha256": {str(p.relative_to(ROOT)): sha(p) for p in (MESSAGES, CSV, ATLAS)}}
    if args.mode == "controls":
        rows = []
        for i in range(CASES):
            seed = 44202000 + i
            pos, neg, candidates, choices = twins(panels, seed)
            a, b = sample_result(panels, rule, [44203000 + i, 44204000 + i], [pos, neg])
            rows.append({"generation_seed": seed, "candidate_facing_counts": candidates,
                         "candidate_peak_and_panel_proposals": choices, "positive": a, "null": b})
            if (i + 1) % 4 == 0:
                print(f"control twins {i + 1}/{CASES}", flush=True)
        qualified = sum(row["positive"]["call"] and row["positive"]["selected_rank"] == 1 for row in rows)
        false = sum(row["null"]["call"] for row in rows)
        write("controls", {**meta, "cases": rows, "qualified_positives": qualified,
                           "false_calls": false, "qualified": qualified >= 18 and false <= 2}, started)
    else:
        controls = json.loads((RESULTS / "controls.json").read_bytes())
        assert controls["inputs_sha256"] == meta["inputs_sha256"]
        result, = sample_result(panels, rule, [44201001], [[p.labels for p in panels]])
        write("eye", {**meta, "result": result, "preflight_qualified": controls["qualified"],
                      "panels": [panel_receipt(p) for p in panels]}, started)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "eye"))
    parser.add_argument("--utc", required=True)
    run(parser.parse_args())
