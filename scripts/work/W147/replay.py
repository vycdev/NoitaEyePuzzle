#!/usr/bin/env python3
"""Rebuild the physical slices and verify the screen without its scoring code."""

import csv
import gzip
import hashlib
import json
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W147"
GENERATED = ROOT / "generated/work_W147"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"


def physical_bodies():
    json_path = ROOT / "data/derived/messages.json"
    csv_path = ROOT / "data/derived/trigrams.csv"
    packet = json.loads(json_path.read_bytes())["messages"]
    csv_lookup = {}
    with csv_path.open(newline="") as handle:
        for row in csv.DictReader(handle):
            key = row["message"], int(row["index"])
            assert key not in csv_lookup
            csv_lookup[key] = row
    counts = Counter()
    bodies = {}
    for name, message in packet.items():
        physical_rows = message["rows"]
        consumed = []
        prior_values = []
        for index, trigram in enumerate(message["trigrams"]):
            coords = [tuple(coord) for coord in trigram["coordinates"]]
            consumed.extend(coords)
            digits = "".join(str(physical_rows[row][column]) for row, column in coords)
            assert len(digits) == 3
            value = int(digits, 5)
            record = csv_lookup.pop((name, index))
            assert trigram["index"] == index
            assert record["digits_base5"] == digits
            assert value == trigram["value"] == message["values"][index] == int(record["value"])
            assert trigram["type"] == record["type"]
            assert trigram["row_pair"] == int(record["row_pair"])
            counts["physical_eyes"] += len(coords)
            counts["numeric_trigrams"] += 1
            prior_values.append(value)
        expected = [(row, column) for row, values in enumerate(physical_rows)
                    for column in range(len(values))]
        assert sorted(consumed) == expected
        assert len(prior_values) == len(message["values"])
        assert prior_values[1] == 66
        bodies[name[0].upper() + name[-1]] = tuple(prior_values[1:])
    assert not csv_lookup
    return bodies, dict(counts)


def read_atlas():
    atlas = []
    for line in ATLAS.read_text().splitlines():
        cells = [part.strip() for part in line.split("|")]
        if len(cells) != 11 or not cells[1].startswith("P"):
            continue
        spans = []
        for leg in cells[2].split(" / "):
            body, interval = leg.split()
            start, end = map(int, interval.strip("[)").split(","))
            assert end - start == int(cells[4])
            spans.append((body, start, end))
        assert spans[1][1] - spans[0][1] == int(cells[3])
        atlas.append((cells[1], *spans))
    assert [row[0] for row in atlas] == [f"P{i:02}" for i in range(1, 19)]
    return atlas


def equality_blocks(values):
    positions = defaultdict(list)
    for index, symbol in enumerate(values):
        positions[symbol].append(index)
    return sorted(map(tuple, positions.values()))


def local_view(values, mode):
    n = len(values)
    left = tuple(values[index] for index in range(n // 2 if mode == "half" else n))
    right = tuple(values[n - 1 - index] for index in range(len(left)))
    return left, right


def edges(views):
    return {tuple(sorted((a, b))) for left, right in views for a, b in zip(left, right)}


def check_edges(graph):
    degrees = Counter(label for edge in graph for label in set(edge))
    if any(n != 1 for n in degrees.values()):
        return None
    return sorted([a, b] for a, b in graph if a != b)


def repeated_blocks(blocks):
    return sum(len(positions) > 1 for positions in blocks)


def replay_leg(values, mode, recorded):
    view = local_view(values, mode)
    partitions = [equality_blocks(part) for part in view]
    matches = partitions[0] == partitions[1]
    graph = edges([view])
    matching = check_edges(graph)
    assert matches == recorded["partition_equal"]
    assert [repeated_blocks(blocks) for blocks in partitions] == recorded["repeat_types"]
    assert (matching is not None) == recorded["involution"]
    assert (matching or []) == recorded["swaps"]
    if recorded["arrow_conflict"] is not None:
        label, mate1, mate2 = recorded["arrow_conflict"]
        assert mate1 != mate2
        assert tuple(sorted((label, mate1))) in graph and tuple(sorted((label, mate2))) in graph
    return view


def replay_comparison(windows, mode, recorded):
    views = [replay_leg(seq, mode, leg) for seq, leg in zip(windows, recorded["legs"])]
    matching = check_edges(edges(views))
    eligible = all(repeated_blocks(equality_blocks(part)) >= 2 for view in views for part in view)
    assert eligible == recorded["repeat_eligible"]
    assert (matching is not None) == recorded["joint_compatible"]
    assert (matching or []) == recorded["swaps"]
    assert bool(recorded["score"]) == (eligible and len(matching or []) >= 2)
    if matching is not None:
        mapping = dict(recorded["joint_arrows"])
        assert all(mapping[mapping[a]] == a for a in mapping)
        assert all(tuple(mapping[a] for a in left) == right for left, right in views)
    else:
        label, mate1, mate2 = recorded["joint_conflict"]
        joint = edges(views)
        assert mate1 != mate2
        assert tuple(sorted((label, mate1))) in joint and tuple(sorted((label, mate2))) in joint


def reference_score(windows, mode):
    views = [local_view(values, mode) for values in windows]
    repeat_ok = all(sum(c > 1 for c in Counter(part).values()) >= 2
                    for view in views for part in view)
    matching = check_edges(edges(views)) if repeat_ok else None
    return repeat_ok, len(matching or []) >= 2


def main():
    start = time.monotonic()
    bodies, counts = physical_bodies()
    atlas = read_atlas()
    crosses = [(f"{i}/{j}", a, b) for (i, a, _), (j, b, _) in combinations(atlas, 2)
               if a[0] != b[0]]
    expected = atlas + crosses[:8]
    primary = json.loads((RESULTS / "screen.json").read_bytes())
    assert len(crosses) == primary["cross_atlas_candidates"]
    for file, digest in primary["input_sha256"].items():
        assert hashlib.sha256((ROOT / file).read_bytes()).hexdigest() == digest
    draws = gzip.decompress((GENERATED / "primary_draws.bin.gz").read_bytes())
    assert hashlib.sha256(draws).hexdigest() == primary["draw_bank_sha256"]
    cursor = 0
    null_totals = Counter()
    eligibility = []
    assert len(primary["rows"]) == 2 * len(expected)
    for index, (ident, a, b) in enumerate(expected):
        assert a[0] != b[0]
        windows = tuple(bodies[body][left:right] for body, left, right in (a, b))
        half, whole = primary["rows"][2 * index:2 * index + 2]
        observed = {"half": half, "whole": whole}
        forward = None
        if index < len(atlas):
            assert equality_blocks(windows[0]) == equality_blocks(windows[1])
            forward = dict(zip(*windows))
            assert len(set(forward.values())) == len(forward)
        for mode, row in observed.items():
            assert row["comparison"] == ident
            assert row["mode"] == mode
            assert row["endpoints"] == [[body, left, right - left] for body, left, right in (a, b)]
            assert row["coupled"] == (forward is not None)
            replay_comparison(windows, mode, row)
        histograms = [Counter(window) for window in windows]
        eligible = Counter()
        scored = Counter()
        for _ in range(primary["draws_per_comparison"]):
            left = draws[cursor:cursor + len(windows[0])]
            cursor += len(left)
            right = draws[cursor:cursor + len(windows[1])]
            cursor += len(right)
            for drawn, histogram in zip((left, right), histograms):
                assert Counter(drawn) == histogram
                assert all(a != b for a, b in zip(drawn, drawn[1:]))
            if forward is not None:
                assert bytes(forward[a] for a in left) == right
            for mode in observed:
                rich, hit = reference_score((left, right), mode)
                eligible[mode] += rich
                scored[mode] += hit
        for mode, row in observed.items():
            assert scored[mode] == row["null_hits"]
            assert row["exceedances"] == (scored[mode] if row["score"] else primary["draws_per_comparison"])
            null_totals[mode] += scored[mode]
        eligibility.append([ident, eligible["half"], eligible["whole"]])
    assert cursor == len(draws) == primary["draw_bank_bytes_uncompressed"]
    order = sorted(primary["rows"], key=lambda row: row["p"])
    running_max = 0.0
    for remaining, row in zip(range(len(order), 0, -1), order):
        assert row["p"] == (1 + row["exceedances"]) / (1 + primary["draws_per_comparison"])
        running_max = max(running_max, remaining * row["p"])
        assert row["p_holm"] == min(1.0, running_max)
    output = {
        **counts,
        "comparison_modes": len(order),
        "leg_mode_checks": 2 * len(order),
        "accepted_reference_pairs": len(expected) * primary["draws_per_comparison"],
        "reference_mode_scores": len(order) * primary["draws_per_comparison"],
        "reference_hits": dict(null_totals),
        "reference_repeat_eligible": eligibility,
        "seconds": time.monotonic() - start,
    }
    (RESULTS / "replay.json").write_text(json.dumps(output, indent=2) + "\n")
    print(output)


if __name__ == "__main__":
    main()
