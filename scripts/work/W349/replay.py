"""Independent W349 geometry, physical extraction, and scalar rule replay."""

import argparse
import csv
import hashlib
import json
import random
import time
from collections import Counter, defaultdict
from itertools import combinations, product
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
EYE = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
RECEIPT = ROOT / "results/work/W349/primary.json"
PACKETS = ROOT / "generated/work_W349/synthetic_packets.json"
REPLAY = ROOT / "results/work/W349/replay.json"


def fold(vertical, horizontal, digit, clockwise):
    """Use oriented plane bases and a local Cartesian quarter turn."""
    u = int(digit == 2) - int(digit == 4)
    v = int(digit == 1) - int(digit == 3)
    for _ in range(clockwise):
        u, v = v, -u
    return tuple(v * a + u * b for a, b in zip(vertical, horizontal))


def geometry(report):
    x, y, z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
    bases = [(z, x), ((0, -1, 0), x), (z, y)]
    point_ids = [(0, 0, 0), x, (-1, 0, 0), y, (0, -1, 0), z, (0, 0, -1)]
    rows = []
    for receipt_row, rotates in zip(report["class_masks_0_to_124"], product(range(4), repeat=3)):
        row = []
        for a in range(125):
            c, ab = a % 5, a // 5
            digits = (ab // 5, ab % 5, c)
            points = frozenset(fold(*basis, digit, turns) for basis, digit, turns in zip(bases, digits, rotates))
            reference = frozenset(p for n, p in enumerate(point_ids) if receipt_row[a] & (2 ** n))
            assert points == reference, (rotates, digits, points, reference)
            row.append(points)
        rows.append(row)
    assert len(rows) == 64
    assert rows[0][int("423", 5)] == frozenset({(-1, 0, 0), (1, 0, 0), (0, 0, -1)})
    return rows


def physical():
    corpus = json.loads(EYE.read_text(encoding="utf-8"))
    raw_csv = {}
    with CSV.open(newline="", encoding="utf-8") as handle:
        for row in csv.DictReader(handle):
            key = row["message"], int(row["index"])
            assert key not in raw_csv
            raw_csv[key] = row
    bodies = {}
    visited = 0
    for name, packet in corpus["messages"].items():
        number = ("E" if name.startswith("east") else "W") + name[-1]
        strings = packet["rendered_stream"].removesuffix("5").split("5")
        grid = {(r, c): int(digit) for r, line in enumerate(strings) for c, digit in enumerate(line)}
        assert [[grid[r, c] for c in range(len(line))] for r, line in enumerate(strings)] == packet["rows"]
        used = {}
        values = []
        for top in range(0, len(strings), 2):
            for k in range(len(strings[top])):
                if k % 3 == 1:
                    continue
                if k % 3 == 0:
                    spots = ((top, k), (top, k + 1), (top + 1, k))
                    shape = "up"
                else:
                    spots = ((top + 1, k), (top + 1, k - 1), (top, k))
                    shape = "down"
                glyphs = [grid[spot] for spot in spots]
                for spot, digit in zip(spots, glyphs):
                    assert spot not in used
                    used[spot] = digit
                wire = raw_csv.pop((name, len(values)))
                assert wire["type"] == shape and int(wire["row_pair"]) == top // 2
                assert wire["digits_base5"] == "".join(map(str, glyphs))
                rank = 0
                for digit in glyphs:
                    rank = rank * 5 + digit
                assert int(wire["value"]) == rank
                values.append(rank)
        assert used == grid
        assert values == packet["values"]
        bodies[number] = values
        visited += len(used)
    assert not raw_csv
    return bodies, visited


def coordinates():
    rows = json.loads(ATLAS.read_text(encoding="utf-8"))["rows"]
    seen = set()
    stages = ([], [])
    for i, row in enumerate(rows, start=1):
        assert row["id"] == f"P{i:02d}"
        left_name, right_name = row["bodies"]
        (lo, hi), (start, end) = row["coordinates"]
        assert hi - lo == end - start == row["length"]
        assert start - lo == row["offset"]
        first = [(left_name, j + 1) for j in range(lo, hi)]
        second = [(right_name, j + 1) for j in range(start, end)]
        for edge in map(frozenset, zip(first, second)):
            if len(edge) == 2 and edge not in seen:
                seen.add(edge)
                stages[i > 5].append((row["id"], *sorted(edge)))
    return stages


def plain_scores(bodies, stages, projections, renamings, expected, detail):
    def align(rows):
        return [(bodies[a][x], bodies[b][y]) for _, (a, x), (b, y) in rows]

    early, late = (align(rows) for rows in stages)
    raw_early = sum(a == b for a, b in early)
    raw_late = sum(a == b for a, b in late)
    assert raw_early == expected["training_raw_equal"]
    assert raw_late == expected["holdout_raw_equal"]
    early = [p for p in early if p[0] != p[1]]
    late_unequal = [p for p in late if p[0] != p[1]]
    # Encode class membership as plain class ranks, and compare at each cell.
    ranks = [{glyph: rank for glyph, rank in chart.items()} for chart in projections]

    def score(pairs, table):
        return sum(table[a] == table[b] for a, b in pairs)

    def choice(training):
        scores = [score(training, row) for row in ranks]
        best = max(scores)
        return scores.index(best), best, scores

    idx, score_early, all_early = choice(early)
    all_late = [score(late_unequal, row) for row in ranks]
    score_late = all_late[idx]
    assert (idx, score_early, score_late) == (
        expected["setting"], expected["training_gain"], expected["holdout_gain"],
    )
    evidence = defaultdict(Counter)
    chosen = ranks[idx]
    replay_bits = []
    for (ident, p, q), (a, b) in zip(stages[1], late):
        raw = a == b
        gain = a != b and chosen[a] == chosen[b]
        evidence[p[0], q[0]].update({"used": 1, "raw_equal": raw, "gain": gain})
        replay_bits.append([ident, list(p), list(q), raw, gain])
    assert {"/".join(p): dict(tally) for p, tally in evidence.items()} == expected["holdout_by_panel_pair"]
    supported = [set(p) for p, tally in evidence.items() if tally["gain"]]
    support = any(left.isdisjoint(right) for left, right in combinations(supported, 2))
    null = []
    for rename in renamings:
        shuffled_train = [(rename[a], rename[b]) for a, b in early]
        new_i, new_train, _ = choice(shuffled_train)
        new_holdout = score([(rename[a], rename[b]) for a, b in late_unequal], ranks[new_i])
        null.append([new_i, new_train, new_holdout])
    count = 1 + sum(score >= score_late for _, _, score in null)
    assert count == expected["tail_numerator"]
    assert len(null) + 1 == expected["tail_denominator"]
    assert support == expected["panel_disjoint_support"]
    assert (count <= 20 and support) == expected["called"]
    if detail:
        assert all_early == expected["train_gains"]
        assert all_late == expected["holdout_gains"]
        assert replay_bits == expected["holdout_cells"]
        assert null == expected["null_selected"]
    return len(stages[1])


def run(utc):
    start = time.perf_counter()
    primary = json.loads(RECEIPT.read_text(encoding="utf-8"))
    geometry_rows = geometry(primary)
    bodies, physical_glyphs = physical()
    stages = coordinates()
    palette = sorted({glyph for values in bodies.values() for glyph in values[1:]})
    assert palette == primary["palette"]
    assert list(map(len, stages)) == [primary["training_cells"], primary["holdout_cells"]]
    projections = []
    for row in geometry_rows:
        ids = {x: i for i, x in enumerate(sorted(set(tuple(sorted(dots)) for dots in row)))}
        projections.append({glyph: ids[tuple(sorted(row[glyph]))] for glyph in palette})
    rng = random.Random(34901001)
    renamings = [dict(zip(palette, rng.sample(palette, len(palette)))) for _ in range(399)]
    eye_cells = plain_scores(bodies, stages, projections, renamings, primary["eye"], True)
    packet_bytes = PACKETS.read_bytes()
    assert hashlib.sha256(packet_bytes).hexdigest() == primary["regenerable_synthetic_sha256"]
    packets = json.loads(packet_bytes)
    assert len(packets) == primary["eligible_controls"]
    synthetic_cells = 0
    for packet in packets:
        pr, wrong = packet["positive"], packet["wrong"]
        given = primary["controls"][packet["index"]]
        chart = projections[given["plant_setting"]]
        assert all(chart[pr[a][j]] == chart[pr[b][k]] for window in stages for _, (a, j), (b, k) in window)
        twin = {(x, y) for name, values in pr.items() for x, y in zip(values[1:], wrong[name][1:])}
        assert len(twin) == len({x for x, _ in twin}) == len({y for _, y in twin})
        for arm in ("positive", "wrong"):
            synthetic_cells += plain_scores(packet[arm], stages, projections, renamings, given[arm], False)
    result = {
        "utc_before_replay": utc,
        "source_hashes": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                          for path in (ATLAS, RECEIPT, Path(__file__))},
        "projection_cells": 64 * 125,
        "archive_physical_eyes": physical_glyphs,
        "archive_trigrams": sum(map(len, bodies.values())),
        "eye_holdout_physical_pairs": eye_cells,
        "eye_holdout_setting_cells": eye_cells * 64,
        "eye_null_selector_rows": 399,
        "synthetic_packets": 2 * len(packets),
        "synthetic_holdout_physical_pairs": synthetic_cells,
        "synthetic_null_tails": 2 * len(packets),
        "elapsed_seconds": time.perf_counter() - start,
    }
    REPLAY.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(result)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--utc", required=True, help="UTC timestamp from date -u")
    run(parser.parse_args().utc)
