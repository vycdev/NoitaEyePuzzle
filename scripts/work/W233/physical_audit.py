"""Reconstruct recorded core types directly from physical cell coordinates."""

import csv
from collections import Counter, defaultdict
from itertools import combinations
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
WINDOWS = (
    (8, "east4", 71, "west4", 74, 26),
    (10, "east4", 60, "east5", 61, 25),
    (14, "west4", 71, "east5", 69, 25),
    (17, "west4", 37, "east5", 36, 25),
)
MENU = 82 ** 3


def physical_cell(panel, body_offset, messages, csv_rows):
    idx = body_offset + 1
    message = messages[panel]
    trigram = message["trigrams"][idx]
    coords = tuple(map(tuple, trigram["coordinates"]))
    assert trigram["index"] == idx and len(set(coords)) == 3
    first, second, third = coords
    mode = trigram["type"]
    if mode == "up":
        row, left = first
        assert (second, third) == ((row, left + 1), (row + 1, left))
    else:
        assert mode == "down"
        row, right = first
        row, left = row - 1, right - 2
        assert (second, third) == ((row + 1, left + 1), (row, left + 2))
    assert row % 2 == 0 and left % 3 == 0
    digits = [message["rows"][r][c] for r, c in coords]
    assert digits == trigram["digits"]
    code = int("".join(map(str, digits)), 5)
    csv_row = csv_rows[panel, idx]
    assert code == message["values"][idx] == trigram["value"] == int(csv_row["value"])
    assert mode == csv_row["type"] and row // 2 == trigram["row_pair"] == int(csv_row["row_pair"])
    assert digits == list(map(int, csv_row["digits_base5"]))
    return code, {"panel": panel, "body_offset": body_offset, "trigram_index": idx,
                  "coordinates": coords, "digits": digits}


def main():
    derived = ROOT / "data/derived"
    messages = json.loads((derived / "messages.json").read_text())["messages"]
    with (derived / "trigrams.csv").open(newline="") as handle:
        csv_rows = {(row["message"], int(row["index"])): row for row in csv.DictReader(handle)}
    spans = defaultdict(list)
    for i, src, start, dst, target, n in WINDOWS:
        for offset in range(n):
            x, first = physical_cell(src, start + offset, messages, csv_rows)
            y, second = physical_cell(dst, target + offset, messages, csv_rows)
            spans[i, x, y].append({"offset": offset, "source": first, "target": second})
    results = ROOT / "results/work/W233"
    coverage = json.loads((results / "coverage.json").read_text())
    final = json.loads((results / "minimal_core.json").read_text())
    if "verified" not in final:
        record = json.loads((results / "common_core.json").read_text())["cores"][0]
    else:
        record = final["verified"]
    core = set(record["rows"])
    arrows = list(map(tuple, record["raw_arrows"]))
    full = sorted(spans)
    assert len(full) == 94 and sum(map(len, spans.values())) == 101
    assert arrows == [full[j] for j in sorted(core)]
    bad = [set(trail) for trail in coverage["input"]["bad_type_paths"]]
    for path in bad:
        a, b, c = sorted((full[j] for j in path), key=lambda x: x[0])
        assert (a[0], b[0], c[0]) == (8, 10, 14) and a[1] == b[1] and a[2] == c[1] and b[2] != c[2]
    assert not core.intersection(set().union(*bad))
    triangles = [tri for tri in coverage["input"]["composition_anchors"] if set(tri) <= core]
    assert len(triangles) >= 3 and sum(map(len, triangles)) == len(set().union(*map(set, triangles)))
    for a, b, c in triangles:
        i, x, y = full[a]
        j, z, t = full[b]
        k, u, v = full[c]
        assert (i, j, k) == (8, 14, 10) and (y, x, t) == (z, u, v)
    counts = [Counter() for _ in range(4)]
    for size in range(4):
        for removed in combinations(range(len(full)), size):
            choice = set(removed)
            if all(choice & trail for trail in bad):
                assert len(choice & core) <= 1
                counts[size][str(len(choice & core))] += 1
            else:
                counts[size]["composition"] += 1
    assert [sum(c.values()) for c in counts] == [1, 94, 4371, 134044]
    assert all(row["excluded"] == sum(a.values()) for a, row in zip(counts, coverage["counts"]))
    report = {
        "core_rows": [{"type": j, "arrow": a, "cells": spans[a]} for j, a in zip(sorted(core), arrows)],
        "anchor_triangles": triangles, "counts_by_core_deletions": counts,
        "physical_aligned_rows": 101, "physical_triangle_reads": 202,
        "total_multiplier_profiles_per_retained_core": MENU,
    }
    file = results / "physical.json"
    file.write_text(json.dumps(report, separators=(",", ":"), sort_keys=True) + "\n")
    print("Physical core", len(core), "types; counts", counts)


if __name__ == "__main__":
    main()
