#!/usr/bin/env python3
"""W155's fixed literal chart transfer, with controls preceding Eye access."""

import csv
import hashlib
import itertools
import json
import random
import string
import sys
import time
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W014"))
from replay_rank_template import normalize, pattern
from replay import physical_packet, verify

NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
RESULT = ROOT / "results/work/W155/literal.json"
SOURCE = tuple(map(normalize, (
    "IN DEI NOMINE SANCTISSIMO AC REVERENTISSIMO FRATRI",
    "EPISCOPO",
    "URBIS EPISCOPUS",
    "IN DOMINO SEMPITERNAM SALUTEM",
)))
STARTS = (0, 2)
WIDTHS = tuple(itertools.product(range(3, 9), range(6, 17)))


def spans(start, widths, source):
    first, combined = widths
    positions = [start]
    for length, gap in zip(map(len, source), (first, combined, 0)):
        positions.append(positions[-1] + length + gap)
    return tuple(slice(left, left + len(text)) for left, text in zip(positions, source))


def load_csv():
    bodies = {name: [] for name in NAMES}
    with CSV.open(newline="") as stream:
        for row in csv.DictReader(stream):
            values = bodies[row["message"]]
            assert int(row["index"]) == len(values)
            values.append(int(row["value"]))
    assert all(body[1] == 66 for body in bodies.values())
    return {name: tuple(body[1:]) for name, body in bodies.items()}


def totals_by_body(counts):
    return sum(sum(left.values()) * sum(right.values()) -
               sum(n * right[total] for total, n in left.items())
               for left, right in itertools.combinations(counts, 2))


def scan(bodies, source):
    opening = "".join(source[:3])
    first, training, greeting = map(pattern, (source[0], opening, source[-1]))
    trained = set(opening)
    forced = tuple((index, letter) for index, letter in enumerate(source[-1]) if letter in trained)
    reports = []
    for start in STARTS:
        groups = defaultdict(list)
        counts = defaultdict(Counter)
        report = dict(start=start, starts_with_first_span=[], layouts=0,
                      greeting_shape=0, training_layouts=0, eligible_pairs=0,
                      joint_training=0, enough_forced=0, forced_match=0, hits=[])
        for name, body in bodies.items():
            first_ok = pattern(body[start:start + len(first)]) == first
            if first_ok:
                report["starts_with_first_span"].append(name)
            counts[name]  # Keep the body even if no layout fits.
            for widths in WIDTHS:
                slices = spans(start, widths, source)
                if slices[-1].stop > len(body):
                    continue
                counts[name][sum(widths)] += 1
                report["layouts"] += 1
                last = body[slices[-1]]
                report["greeting_shape"] += pattern(last) == greeting
                if not first_ok:
                    continue
                glyphs = tuple(itertools.chain.from_iterable(body[s] for s in slices[:3]))
                if pattern(glyphs) == training:
                    report["training_layouts"] += 1
                    groups[glyphs].append((name, widths, last))
        report["eligible_pairs"] = totals_by_body(counts.values())
        for training_glyphs, legs in groups.items():
            chart = dict(zip(opening, training_glyphs))
            for left, right in itertools.combinations(legs, 2):
                if left[0] == right[0] or sum(left[1]) == sum(right[1]):
                    continue
                report["joint_training"] += 1
                if len(forced) < 8:
                    continue
                report["enough_forced"] += 1
                if any(last[i] != chart[letter] for _, _, last in (left, right) for i, letter in forced):
                    continue
                report["forced_match"] += 1
                all_text = opening + source[-1] * 2
                all_glyphs = training_glyphs + left[-1] + right[-1]
                if pattern(all_text) == pattern(all_glyphs):
                    hit = (left[:2], right[:2])
                    full_chart = dict(zip(all_text, all_glyphs))
                    for name, widths in hit:
                        for text, indices in zip(source, spans(start, widths, source)):
                            assert tuple(full_chart[letter] for letter in text) == bodies[name][indices]
                    report["hits"].append(hit)
        report["hits"].sort()
        reports.append(report)
    return reports


def plant(case):
    rng = random.Random(20261203155000 + case)
    chart = dict(zip(string.ascii_uppercase, rng.sample(range(83), 26)))
    shifted = dict(zip(string.ascii_uppercase, list(chart.values())[1:] + list(chart.values())[:1]))
    unused = sorted(set(range(83)).difference(chart.values()))
    start = STARTS[case % 2]
    true_widths = [WIDTHS[(9 * (case // 2) + i) % len(WIDTHS)] for i in range(len(NAMES))]
    shared = {}
    split = {}
    for name, widths in zip(NAMES, true_widths):
        body = rng.choices(unused, k=128)
        slices = spans(start, widths, SOURCE)
        for text, indices in zip(SOURCE, slices):
            body[indices] = [chart[letter] for letter in text]
        shared[name] = tuple(body)
        body[slices[-1]] = [shifted[letter] for letter in SOURCE[-1]]
        split[name] = tuple(body)
    true_pairs = {(a, b) for a, b in itertools.combinations(zip(NAMES, true_widths), 2)
                  if sum(a[1]) != sum(b[1])}
    return start, true_widths, true_pairs, chart, shifted, shared, split


def assert_plant_chart(packet, start, widths, chart, last_chart):
    cells = 0
    for name, (first, combined) in zip(NAMES, widths):
        cursor = start
        for text, code, skip in zip(SOURCE, (chart, chart, chart, last_chart), (first, combined, 0, 0)):
            for letter in text:
                assert packet[name][cursor] == code[letter]
                cursor += 1
                cells += 1
            cursor += skip
    return cells


def shuffled(case):
    rng = random.Random(20261203156000 + case)
    spans = []
    for span in SOURCE:
        letters = list(span)
        rng.shuffle(letters)
        spans.append("".join(letters))
    return tuple(spans)


def max_count(reports):
    return max(len(row["hits"]) for row in reports)


def compact(reports):
    return [{**row, "hits": len(row["hits"])} for row in reports]


def main():
    before = time.monotonic()
    report = {"source": SOURCE, "controls": [], "nulls": []}
    for case in range(16):
        start, widths, expected, chart, shifted, shared, split = plant(case)
        row = dict(case=case, true_start=start, true_widths=widths, expected_pairs=len(expected))
        for kind, packet, last_chart in (("shared", shared, chart), ("split", split, shifted)):
            scores = scan(packet, SOURCE)
            verify(packet, SOURCE, scores)
            row[kind] = compact(scores)
            row[kind + "_cells"] = assert_plant_chart(packet, start, widths, chart, last_chart)
            planted = scores[STARTS.index(start)]
            if kind == "shared":
                assert expected <= set(planted["hits"])
            else:
                assert planted["joint_training"] >= len(expected)
                assert planted["enough_forced"] >= len(expected)
                assert planted["greeting_shape"] >= len(NAMES)
                assert max_count(scores) == 0
        report["controls"].append(row)
    report["controls_seconds"] = time.monotonic() - before

    bodies = load_csv()
    physical, frame = physical_packet(JSON, CSV)
    assert physical == bodies
    report["frame"] = frame
    report["lengths"] = {name: len(cells) for name, cells in bodies.items()}
    report["eye"] = scan(bodies, SOURCE)
    report["eye_replay"] = verify(physical, SOURCE, report["eye"])
    for case in range(199):
        source = shuffled(case)
        scores = scan(bodies, source)
        verify(physical, source, scores)
        report["nulls"].append(compact(scores))
    max_observed = max_count(report["eye"])
    n_tail = sum(max(row["hits"] for row in scores) >= max_observed for scores in report["nulls"])
    report["tail"] = {"at_least_observed": n_tail, "numerator": n_tail + 1, "denominator": 200}
    report["pins"] = {path.name: hashlib.sha256(path.read_bytes()).hexdigest() for path in (CSV, JSON)}
    report["seconds"] = time.monotonic() - before
    RESULT.write_text(json.dumps(report, indent=2) + "\n")
    print(json.dumps({key: report[key] for key in ("source", "lengths", "eye", "tail", "seconds")}, indent=2))


if __name__ == "__main__":
    main()
