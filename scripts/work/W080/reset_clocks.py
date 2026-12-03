"""Test one fixed visible reset label at the registered passage starts."""

import argparse
import hashlib
import json
import random
import re
import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from fa2101_glyphs import CSV_PATH, JSON_PATH, ORDER, published_sheet

ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
RESULTS = ROOT / "results/work/W080"
START = 24
PACKETS = 399
ROTATION_SEED = 800801
NAMES = tuple(name[0].upper() + name[-1] for name in ORDER)


@dataclass(frozen=True)
class Passage:
    name: str
    left: tuple
    right: tuple
    ends: tuple


def read_catalogue():
    atlas = ATLAS.read_text()
    pattern = r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\) \|"
    rows = []
    for name, first, left, left_end, second, right, right_end in re.findall(pattern, atlas, re.M):
        assert NAMES.index(first) < NAMES.index(second)
        rows.append(Passage(name, (first, int(left)), (second, int(right)), (int(left_end), int(right_end))))
    assert [row.name for row in rows] == [f"P{i:02}" for i in range(1, 19)]

    table = atlas.split("## Passage table", 1)[1].split("## Context termination table", 1)[0]
    table_rows = [line.split("|")[1:-1] for line in table.splitlines() if line.startswith("| P")]
    assert len(table_rows) == len(rows)
    for row, fields in zip(rows, table_rows):
        assert row.name == fields[0].strip()
        assert row.right[1] - row.left[1] == int(fields[2])
        assert row.ends[0] - row.left[1] == row.ends[1] - row.right[1] == int(fields[3])
    return rows


def read_inputs():
    rows = read_catalogue()
    from_csv = published_sheet()
    from_json = json.loads(JSON_PATH.read_text())["messages"]
    assert tuple(from_csv) == ORDER
    assert all(list(from_json[name]["values"]) == from_csv[name] for name in ORDER)
    bodies = {short: tuple(from_csv[name][1:]) for short, name in zip(NAMES, ORDER)}
    companion = {short: tuple(from_json[name]["values"][1:]) for short, name in zip(NAMES, ORDER)}
    assert all(body[0] == 66 for body in bodies.values())
    assert sum(map(len, bodies.values())) == 1027
    assert all(no_doubles(sequence) for sequence in bodies.values())
    labels = sorted({cell for body in bodies.values() for cell in body})
    assert len(labels) == 83
    for row in rows:
        lhs = bodies[row.left[0]][row.left[1]:row.ends[0]]
        rhs = bodies[row.right[0]][row.right[1]:row.ends[1]]
        assert row.left[1] >= START and row.right[1] >= START
        assert len(lhs) == len(rhs) == row.ends[0] - row.left[1]
        assert len(set(lhs)) == len(set(rhs)) == len(set(zip(lhs, rhs)))
        assert all((lhs[i] == lhs[j]) == (rhs[i] == rhs[j])
                   for i in range(len(lhs)) for j in range(i))
    return rows, bodies, companion, labels


def distinct_comparisons(rows):
    comparisons = defaultdict(list)
    for row in rows:
        comparisons[row.left, row.right].append(row.name)
    return dict(comparisons)


def snapshots(bodies, endpoints, start):
    starts_by_body = defaultdict(set)
    for name, cell in endpoints:
        starts_by_body[name].add(cell)
    result = {}
    for name, starts in starts_by_body.items():
        last_seen = {}
        for cell in range(start, max(starts) + 1):
            if cell in starts:
                result[name, cell] = {label: cell - pos for label, pos in last_seen.items()}
            last_seen[bodies[name][cell]] = cell
    return result


def marker_stats(bodies, comparisons, labels, start=START):
    ages = snapshots(bodies, {cell for edge in comparisons for cell in edge}, start)
    totals = {label: {"hits": [], "conflicts": []} for label in labels}
    for left, right in comparisons:
        for label in ages[left].keys() & ages[right].keys() & totals.keys():
            left_age, right_age = ages[left][label], ages[right][label]
            category = "hits" if left_age == right_age else "conflicts"
            totals[label][category].append((left, right, left_age, right_age))
    for stats in totals.values():
        hits = stats["hits"]
        stats["hit_pairs"] = len({(left[0], right[0]) for left, right, _, _ in hits})
        stats["hit_pair_offsets"] = len({
            (left[0], right[0], right[1] - left[1]) for left, right, _, _ in hits
        })
        stats["unique_hit_reset_cells"] = len({
            (point[0], point[1] - age)
            for left, right, age, _ in hits for point in (left, right)
        })
        stats["qualified"] = stats["hit_pairs"] >= 4 and not stats["conflicts"]
    return totals


def readout(totals):
    return {
        label: (len(counts["hits"]), len(counts["conflicts"]), counts["hit_pairs"],
                counts["hit_pair_offsets"], counts["qualified"])
        for label, counts in totals.items()
    }


def packet_max(totals):
    return max((row["hit_pair_offsets"] for row in totals.values() if row["qualified"]), default=0)


def replay(bodies, rows, labels, start=START):
    positions = {}
    for name, sequence in bodies.items():
        index = defaultdict(list)
        for cell, label in enumerate(sequence):
            if cell >= start:
                index[label].append(cell)
        positions[name] = index

    def previous(body, endpoint, label):
        appearances = positions[body][label]
        before = bisect_left(appearances, endpoint)
        return appearances[before - 1] if before else None

    answers = {}
    edges = {(row.left, row.right) for row in rows}
    for label in labels:
        groups, pairs = set(), set()
        hit_count = difference_count = 0
        for (lhs, a), (rhs, b) in edges:
            first, second = previous(lhs, a, label), previous(rhs, b, label)
            if first is None or second is None:
                continue
            if second - first == b - a:
                hit_count += 1
                groups.add((lhs, rhs, b - a))
                pairs.add(frozenset((lhs, rhs)))
            else:
                difference_count += 1
        answers[label] = hit_count, difference_count, len(pairs), len(groups), len(pairs) >= 4 and difference_count == 0
    return answers


def no_doubles(sequence):
    return all(a != b for a, b in zip(sequence, sequence[1:]))


def rotate(sequence, cut, start=START):
    return sequence[:start] + sequence[start + cut:] + sequence[start:start + cut]


def legal_cuts(sequence, start=START):
    # The original body has no doubles, so only the two new joins can fail.
    return [
        cut for cut in range(len(sequence) - start)
        if sequence[start - 1] != sequence[start + cut]
        and (cut == 0 or sequence[-1] != sequence[start])
    ]


def brute_cuts(sequence, start=START):
    prefix, suffix = sequence[:start], sequence[start:]
    return [
        cut for cut in range(len(suffix))
        if no_doubles(prefix + suffix[cut:] + suffix[:cut])
    ]


def control_rows(points):
    return [Passage(f"C{i}", left, right, (left[1] + 1, right[1] + 1))
            for i, (left, right) in enumerate(points, 1)]


def control_fixture():
    marker = 82
    bodies = {name: tuple((cell + body) % 80 for cell in range(60)) for body, name in enumerate("ABCDE")}
    chain = [("A", 35), ("B", 37), ("C", 40), ("D", 45), ("E", 48)]
    edges = list(zip(chain, chain[1:]))
    edges += [(("B", 42), ("C", 45)), edges[0]]
    rows = control_rows(edges)
    edits = chain + [("B", 42), ("C", 45)]
    for name, endpoint in edits:
        pos = endpoint - 3
        bodies[name] = bodies[name][:pos] + (marker,) + bodies[name][pos + 1:]
    # A marker on the first cell of a core is not its own predecessor.
    sequence = bodies["A"]
    bodies["A"] = sequence[:35] + (marker,) + sequence[36:]
    return bodies, rows, marker


def control():
    bodies, rows, marker = control_fixture()
    labels = sorted({label for series in bodies.values() for label in series})
    comparisons = distinct_comparisons(rows)
    positive = marker_stats(bodies, comparisons, labels)
    assert readout(positive) == replay(bodies, rows, labels)
    assert readout(positive)[marker] == (5, 0, 4, 4, True)
    assert {right[1] - left[1] for left, right in comparisons} == {2, 3, 5}
    assert [label for label, row in positive.items() if row["qualified"]] == [marker]

    # Shift the later B predecessor only. The agreeing B/C row still occupies
    # the same group, so dropping unequal rows by pair-offset would miss the veto.
    altered = dict(bodies)
    later_marker = 39
    series = altered["B"]
    altered["B"] = series[:later_marker] + (series[later_marker + 1], marker) + series[later_marker + 2:]
    violation = marker_stats(altered, comparisons, labels)
    assert readout(violation) == replay(altered, rows, labels)
    assert readout(violation)[marker] == (4, 1, 4, 4, False)

    missing = dict(bodies)
    missing["E"] = tuple(81 if label == marker else label for label in bodies["E"])
    unavailable = marker_stats(missing, comparisons, labels)
    assert readout(unavailable) == replay(missing, rows, labels)
    assert readout(unavailable)[marker] == (4, 0, 3, 3, False)

    boundary = {"A": tuple(range(24)) + (marker, 1, 2), "B": tuple(range(24)) + (marker, 1, 2)}
    boundary_rows = control_rows([(("A", 25), ("B", 25)), (("A", 24), ("B", 25))])
    at_boundary = marker_stats(boundary, distinct_comparisons(boundary_rows), [marker])
    assert readout(at_boundary) == replay(boundary, boundary_rows, [marker]) == {marker: (1, 0, 1, 1, False)}
    assert at_boundary[marker]["hits"][0][2:] == (1, 1)
    assert all(no_doubles(sequence) for packet in (bodies, altered, missing) for sequence in packet.values())
    prefix_join = (0, 2, 0, 1)
    wrap_join = (0, 1, 2, 1)
    assert legal_cuts(prefix_join, 1) == brute_cuts(prefix_join, 1) == [0, 2]
    assert legal_cuts(wrap_join, 1) == brute_cuts(wrap_join, 1) == [0]
    return {
        "planted_marker": marker,
        "distinct_offsets": 3,
        "comparison_rows": len(rows),
        "distinct_endpoints_pairs": len(comparisons),
        "positive": readout(positive)[marker],
        "one_cell_violation": readout(violation)[marker],
        "missing_last_reset": readout(unavailable)[marker],
        "boundary_and_join_checks": "passed",
    }


def tail(observed, null_scores):
    return (1 + sum(score >= observed for score in null_scores)) / (1 + len(null_scores))


def dump(name, data):
    RESULTS.mkdir(parents=True, exist_ok=True)
    (RESULTS / name).write_text(json.dumps(data, indent=2) + "\n")


def primary():
    clock = perf_counter()
    controls = control()
    rows, bodies, companion, labels = read_inputs()
    comparisons = distinct_comparisons(rows)
    observed = marker_stats(bodies, comparisons, labels)
    assert readout(observed) == replay(companion, rows, labels)

    choices = {name: legal_cuts(body) for name, body in bodies.items()}
    for name in bodies:
        assert choices[name] == brute_cuts(companion[name])
    rng = random.Random(ROTATION_SEED)
    tests = []
    for _ in range(PACKETS):
        cuts = {name: rng.choice(choices[name]) for name in bodies}
        packet = {name: rotate(body, cuts[name]) for name, body in bodies.items()}
        totals = marker_stats(packet, comparisons, labels)
        checked = replay(packet, rows, labels)
        assert readout(totals) == checked
        maximum = packet_max(totals)
        tests.append({
            "cuts": list(cuts.values()),
            "max": maximum,
            "qualified_markers": [label for label in labels if totals[label]["qualified"]],
            "max_hit_pairs_without_veto": max(
                (d["hit_pairs"] for d in totals.values() if not d["conflicts"]), default=0
            ),
        })
    maximum = packet_max(observed)
    null_scores = [trial["max"] for trial in tests]
    result = {
        "inputs_sha256": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (CSV_PATH, JSON_PATH, ATLAS)},
        "controls": controls,
        "body_order": list(bodies),
        "body_lengths": {name: len(body) for name, body in bodies.items()},
        "body_start": START,
        "rows": [vars(row) for row in rows],
        "comparisons": [(left, right, ids) for (left, right), ids in comparisons.items()],
        "marker_report": observed,
        "observed_max": maximum,
        "qualified_markers": [label for label in labels if observed[label]["qualified"]],
        "eligible_label_row_cells": sum(len(d["hits"]) + len(d["conflicts"]) for d in observed.values()),
        "legal_cuts": choices,
        "null_seed": ROTATION_SEED,
        "null_packets": tests,
        "null_max_histogram": dict(sorted(Counter(null_scores).items())),
        "p_inclusive": tail(maximum, null_scores),
        "elapsed_seconds": perf_counter() - clock,
    }
    dump("primary.json", result)
    print(json.dumps({key: result[key] for key in
                      ("controls", "observed_max", "qualified_markers", "eligible_label_row_cells",
                       "null_max_histogram", "p_inclusive", "elapsed_seconds")}, indent=2))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    if args.controls_only:
        print(json.dumps(control(), indent=2))
    else:
        primary()
