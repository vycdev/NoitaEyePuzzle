"""Independent W267 geometry, physical-frame, relation and null replay."""

import csv
import gzip
import hashlib
import json
import random
import subprocess
import time
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W267"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
NAMES = "E1 W1 E2 W2 E3 W3 E4 W4 E5".split()
PERIODS = 3, 5, 7
ARMS = "plant phase_blind no_double".split()


def read(name):
    return json.loads((OUT / name).read_text())


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def physical_bodies():
    source = json.loads((ROOT / "data/derived/messages.json").read_text())
    assert source["orientation_labels"] == ["center", "up", "right", "down", "left"]
    frames, first_pupils = [], []
    expected_csv = []
    for engine_id, name in enumerate(NAMES):
        full = ("east" if name[0] == "E" else "west") + name[1]
        obj = source["messages"][full]
        physical = obj["rendered_stream"].split("5")
        assert physical.pop() == ""
        assert [list(map(int, row)) for row in physical] == obj["rows"]
        assert len(physical) % 2 == 0 and obj["engine_id"] == engine_id
        values, pupils = [], []
        for r in range(0, len(physical), 2):
            upper, lower = physical[r:r + 2]
            visited = set()
            for col in range(max(len(upper), len(lower))):
                # The leading corner has column residue 0 for up and 2 for down.
                if col % 3 == 0 and col < len(upper):
                    coordinates = ((r, col), (r, col + 1), (r + 1, col))
                    orientation = "up"
                elif col % 3 == 2 and col < len(lower):
                    coordinates = ((r + 1, col), (r + 1, col - 1), (r, col))
                    orientation = "down"
                else:
                    continue
                assert visited.isdisjoint(coordinates)
                visited.update(coordinates)
                word = "".join(physical[row][column] for row, column in coordinates)
                index = len(values)
                values.append(int(word, 5))
                pupils.append((*coordinates[0], int(word[0])))
                assert obj["trigrams"][index]["coordinates"] == [list(cell) for cell in coordinates]
                expected_csv.append([full, str(index), str(r // 2), orientation, word, str(values[-1])])
            assert len(visited) == len(upper) + len(lower)
        frames_expected = (50, 80, 36, 76, 63, 34, 27, 77, 33)
        assert values == obj["values"] and values[:2] == [frames_expected[engine_id], 66]
        frames.append(values[1:])
        first_pupils.append(pupils[1:])
    with (ROOT / "data/derived/trigrams.csv").open(newline="") as handle:
        header, *rows = csv.reader(handle)
        assert header == ["message", "index", "row_pair", "type", "digits_base5", "value"]
        assert rows == expected_csv
    return frames, first_pupils


def eye_records():
    table = ATLAS.read_text().split("## Passage table", 1)[1].split("## Context termination table", 1)[0]
    records = []
    for line in table.splitlines():
        columns = line.split("|")
        if len(columns) < 3 or not columns[1].strip().startswith("P"):
            continue
        name, alignment, offset, width = (cell.strip() for cell in columns[1:5])
        spans = []
        for leg in alignment.split(" / "):
            panel, span = leg.split()
            start, end = map(int, span[1:-1].split(","))
            spans.append([(NAMES.index(panel), pos) for pos in range(start, end)])
        assert len(spans[0]) == len(spans[1]) == int(width)
        assert spans[1][0][1] - spans[0][0][1] == int(offset)
        records.extend((name, left, right) for left, right in zip(*spans))
    return records


def synthetic_records():
    records = []
    for half, anchor in enumerate((8, 113)):
        for pair_num, (left, delta) in enumerate(((0, 0), (2, 1), (4, 3), (6, 5), (1, 0), (3, 1), (5, 7), (7, 2))):
            base = anchor + 35 * (left % 2)
            records.extend((f"S{8 * half + pair_num + 1:02}", (left, base + i), (left + 1, base + delta + i))
                           for i in range(24))
    return records


def geometry(records, number_train):
    first = [row for row in records if int(row[0][1:]) <= number_train]
    holdout = [row for row in records if int(row[0][1:]) > number_train]
    buried = set().union(*(row[1:] for row in first))
    allowed = [row for row in holdout if buried.isdisjoint(row[1:])]
    outputs = []
    for original, surviving in ((first, first), (holdout, allowed)):
        unique = {}
        for row in surviving:
            unique.setdefault(tuple(sorted(row[1:])), row)
        rows = list(unique.values())
        summary = {"raw": len(original), "masked": len(original) - len(surviving),
                   "duplicates": len(surviving) - len(rows), "unique": len(rows),
                   "by_leg": dict(Counter(row[0] for row in rows))}
        outputs.append((rows, summary))
    return outputs


def attach(packet, records, physical=None):
    result, breaks = [], []
    for name, a, b in records:
        x, y = packet[a[0]][a[1]], packet[b[0]][b[1]]
        classes = (x // 25 == 0, y // 25 == 0)
        if physical is not None:
            assert classes == (physical[a[0]][a[1]][2] == 0, physical[b[0]][b[1]][2] == 0)
        signed = ((name, a, b), x, y)
        if all(classes):
            result.append(signed)
        elif any(classes):
            breaks.append(signed)
    return result, breaks


def phases(row, period, origins):
    _, a, b = row[0]
    return (a[1] + origins[a[0]]) % period, (b[1] + origins[b[0]]) % period


def relation(pairs, n, shift):
    columns = defaultdict(list)
    identity_errors = []
    diagonal = 0
    for edge, x, y in pairs:
        p, q = phases((edge,), n, shift)
        columns[p, q, x].append((edge, x, y))
        if p == q:
            diagonal += 1
            if x != y:
                identity_errors.append((edge, x, y))
    bad_keys = {key for key, rows in columns.items() if len({last for _, _, last in rows}) > 1}
    repetitions = sum(len(rows) - 1 for rows in columns.values())
    off_diag = sum(len(rows) - 1 for (p, q, _), rows in columns.items() if p != q)
    mapping = {key: rows[0] for key, rows in columns.items()}
    return mapping, repetitions, off_diag, diagonal, identity_errors, bad_keys


def canonical_fit(pairs, period, results):
    mapping, repeats, cross, equal, identity_errors, _ = results
    map_errors = []
    for row in pairs:
        key = (*phases(row, period, (0,) * len(NAMES)), row[1])
        if row[-1] != mapping[key][-1]:
            map_errors.append((key, mapping[key], row))
    return {"repeats": repeats, "off_repeats": cross, "equal": equal, "identity_errors": identity_errors,
            "map_errors": map_errors, "unique_keys": len(mapping), "map": sorted(mapping.items())}


def support_pairs(support):
    panels = {row: tuple(sorted((row[1][0], row[2][0]))) for row in support}
    first = wide = None
    for a, b in combinations(support, 2):
        if panels[a] == panels[b] or a[1] in b[1:] or a[2] in b[1:]:
            continue
        first = first or (a, b)
        if len(set(panels[a] + panels[b])) == 4:
            wide = a, b
            break
    return sorted(set(panels.values())), first, wide


def count_test(pairs, violations, n, shift, fitted, details=False):
    identity_errors, map_errors = [], []
    support = []
    equal = guessed = cross = 0
    for row in pairs:
        edge, x, y = row
        p, q = phases(row, n, shift)
        key = p, q, x
        diagonal = p == q
        predicted = key in fitted
        equal += diagonal
        guessed += predicted
        cross += predicted and not diagonal
        if diagonal and x != y:
            identity_errors.append(row)
        if predicted and fitted[key][-1] != y:
            map_errors.append((key, fitted[key], row))
        if diagonal or predicted:
            support.append(edge)
    groups, independent, four_bodies = [], None, None
    if details or (equal >= 8 and guessed >= 8 and not (violations or identity_errors or map_errors)):
        groups, independent, four_bodies = support_pairs(support)
    limits = min(equal, guessed), equal + guessed
    score = limits if limits[0] >= 8 and independent and not (violations or identity_errors or map_errors) else None
    counts = {"equal": equal, "mapped": guessed, "off_mapped": cross, "pairs": groups, "independent": independent,
              "four_bodies": four_bodies, "identity_errors": identity_errors, "map_errors": map_errors, "score": score}
    return counts


def winner(training, bad_membership, n_test, bad_test, shifts, details=False):
    if bad_membership and not details:
        return (None, None), {}, None
    candidates = {n: relation(training, n, shifts) for n in PERIODS}
    priorities = {(row[1], -n): n for n, row in candidates.items() if not (bad_membership or row[4] or row[5])}
    if not priorities:
        return (None, None), candidates, None
    n = priorities[max(priorities)]
    report = count_test(n_test, bad_test, n, shifts, candidates[n][0], details)
    return (n, report["score"]), candidates, report


def null_replay(train, held, seed, score, expect):
    rng = random.Random(seed)

    def uniform_origin():
        while True:
            proposal = rng.getrandbits(7)
            if proposal < 105:
                return proposal

    draws = [tuple(uniform_origin() for _ in NAMES) for _ in range(399)]
    outcomes = [winner(*train, *held, origins)[0] for origins in draws]
    assert len(outcomes) + 1 == expect["denominator"] and digest(outcomes) == expect["scores_sha256"]
    assert dict(Counter(str(row[0]) for row in outcomes)) == expect["nominees"]
    assert sum(value is not None for _, value in outcomes) == expect["passes"]
    assert 1 + sum(score is None or value is not None and value >= score for _, value in outcomes) == expect["inclusive"]
    return digest(draws)


def check_eye():
    frames, pupils = physical_bodies()
    primary = read("eye.json")
    seal = read("eye_train_seal.json")
    assert digest(frames) == primary["bodies_sha256"] and sha(OUT / "eye_train_seal.json") == primary["seal_sha256"]
    assert all(sha(ROOT / name) == digest_value for name, digest_value in primary["input_sha256"].items())
    geometry_rows = geometry(eye_records(), 9)
    primary_edges = [row[0] for row in geometry_rows]
    assert [row[1] for row in geometry_rows] == [seal["train"], primary["hold"]]
    assert json.loads(json.dumps(primary_edges[1])) == primary["hold_unique_edges"]
    train, held = [attach(frames, records, pupils) for records in primary_edges]
    assert [len(train[0]), len(held[0])] == [seal["both_center"], primary["hold_both_center"]]
    assert json.loads(json.dumps(train[1])) == seal["membership_breaks"]
    assert json.loads(json.dumps(held[1])) == primary["hold_membership_breaks"]
    zero = [0] * len(NAMES)
    observed, candidates, _ = winner(*train, *held, zero, True)
    assert json.loads(json.dumps(observed)) == [primary["nominee"], primary["score"]]
    for n, results in candidates.items():
        existing = seal["periods"][str(n)]
        exact = canonical_fit(train[0], n, results)
        assert json.loads(json.dumps(exact)) == existing
        report = count_test(*held, n, zero, results[0], True)
        assert json.loads(json.dumps(report)) == primary["hold_period_diagnostics"][str(n)]
    assert null_replay(train, held, primary["origin_seed"], observed[1], primary["null"]) == primary["origins_sha256"]
    witnesses = {}
    for label, breaks in (("training", train[1]), ("held", held[1])):
        if not breaks:
            continue
        (leg, a, b), x, y = breaks[0]
        witnesses[label] = {"leg": leg, "endpoints": [[NAMES[panel], cell, glyph, *pupils[panel][cell]]
                                                      for (panel, cell), glyph in ((a, x), (b, y))]}
    return {"physical_triangles": sum(map(len, frames)) + len(frames), "body_cells": sum(map(len, frames)),
            "edges": list(map(len, primary_edges)), "null_draws": 399,
            "first_membership_witnesses": witnesses, "witness_endpoint_format": ["body", "index", "glyph", "row", "col", "digit"]}


def chart_check(packets, records, meta):
    period = meta["period"]
    cycle = dict(enumerate(meta["base"]))
    assert set(cycle.keys()) == set(cycle.values()) and len(cycle) == 25
    orbit = {x: x for x in cycle}
    for _ in range(period):
        orbit = {x: cycle[y] for x, y in orbit.items()}
    assert all(x == y for x, y in orbit.items())
    for index, ((_, a, b), (delta, placebo_delta, complement)) in enumerate(
            zip(records, (meta["leg_charts"][i // 24] for i in range(len(records))))):
        x, y = (packets[0][panel][cell] for panel, cell in (a, b))
        u, v = (packets[1][panel][cell] for panel, cell in (a, b))
        assert x == u and (x == y) == (u == v)
        assert delta == (b[1] - a[1]) % period and (delta == 0) == (placebo_delta == 0)
        assert 0 <= placebo_delta < period
        if index % 24 == 0:
            assert set(complement) == set(range(25, 83))
        if x < 25:
            assert cycle[x] != x
            current = x
            for j in range(period):
                if j == delta:
                    assert y == current
                if j == placebo_delta:
                    assert v == current
                current = cycle[current]
        else:
            assert y == v == complement[x - 25]
    for plant, blind, control in zip(*packets):
        assert Counter(plant) == Counter(control)
        assert all((x < 25) == (y < 25) == (z < 25) for x, y, z in zip(plant, blind, control))
        for body in (plant, blind, control):
            assert len(body) == 180 and all(0 <= x < 83 for x in body)
            assert all(x != y for x, y in zip(body[1:], body[:-1]))


def check_calibration():
    primary = read("calibration.json")
    seal = read("calibration_train_seal.json")
    path = ROOT / primary["carriers"]["path"]
    if path.exists():
        compressed = path.read_bytes()
        storage = "local file"
    else:
        # Regenerate input bytes only. All grading below is independent.
        from screen import synthetic_case, synthetic_legs
        legs = synthetic_legs()
        regenerated = [synthetic_case(case, legs)[0] for case in range(24)]
        compressed = gzip.compress(json.dumps(regenerated, separators=(",", ":")).encode(), mtime=0)
        storage = "regenerated in memory"
    assert hashlib.sha256(compressed).hexdigest() == primary["carriers"]["sha256"]
    assert len(compressed) == primary["carriers"]["bytes"]
    assert sha(OUT / "calibration_train_seal.json") == primary["train_seal_sha256"]
    packets = json.loads(gzip.decompress(compressed))
    records = synthetic_records()
    ((training, train_summary), (heldout, held_summary)) = geometry(records, 8)
    assert [train_summary, held_summary] == [primary["train"], primary["hold"]]
    errors = Counter()
    hits = 0
    for i, arms in enumerate(packets):
        row = primary["cases"][i]
        meta = row["metadata"]
        assert meta["period"] == PERIODS[i % len(PERIODS)] and row["case"] == i
        assert [digest(packet) for packet in arms] == meta["packet_sha256"]
        chart_check(arms, records, meta)
        for label, packet in zip(ARMS, arms):
            fit, test = attach(packet, training), attach(packet, heldout)
            observed, candidates, report = winner(*fit, *test, (0,) * 9, True)
            assert not (fit[1] or test[1])
            expected = row["arms"][label]
            assert json.loads(json.dumps(observed)) == [expected["nominee"], expected["score"]]
            sealed = seal["maps"][i][label]
            assert sealed["nominee"] == observed[0]
            assert digest({n: canonical_fit(fit[0], n, results) for n, results in candidates.items()}) == sealed["train_map_sha256"]
            counts = report and {key: report[key] for key in ("equal", "mapped", "off_mapped")}
            if counts is not None:
                counts.update({key: len(report[key]) for key in ("identity_errors", "map_errors")})
            assert counts == expected["counts"]
            null_replay(fit, test, 267215200 + i, observed[1], expected["null"])
            call = observed[1] is not None and expected["null"]["inclusive"] <= 20
            assert call == expected["call"]
            if label == "plant":
                hits += call and observed[0] == meta["period"]
            else:
                errors[label] += call
    assert hits == primary["exact"] and errors == primary["false"]
    return {"packets": len(packets) * len(ARMS), "packet_bytes": storage,
            "registered_cells": len(packets) * len(ARMS) * len(records),
            "sealed_period_maps": len(packets) * len(ARMS) * len(PERIODS),
            "null_draws": 399 * len(packets) * len(ARMS), "correct_calls": hits, "false_calls": dict(errors)}


def main():
    started, tick = utc(), time.monotonic()
    result = {"started": started, "eye": check_eye(), "calibration": check_calibration(), "finished": utc(),
              "seconds": time.monotonic() - tick}
    (OUT / "replay.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
