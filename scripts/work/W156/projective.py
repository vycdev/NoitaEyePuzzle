"""Screen all common linear mixers using conditional exact-copy invariants."""

import json
import random
import time
from collections import Counter
from itertools import combinations, product

import trial
import replay


P = 83
DIRECTIONS = tuple((1, k) for k in range(P)) + ((0, 1),)
AXIS_PAIRS = {(0, P), (P, 0)}
PAIR_MENU = set(product(range(P + 1), repeat=2)) - {(i, i) for i in range(P + 1)}
ALL_DIRECTIONS = (1 << len(DIRECTIONS)) - 1
INVERSES = [0] + [pow(x, -1, P) for x in range(1, P)]


def canonical_labels(sequence):
    seen = {}
    return tuple(seen.setdefault(x, len(seen)) for x in sequence)


def project(vector, row):
    a, b = DIRECTIONS[row]
    return (a * vector[0] + b * vector[1]) % P


def source_pairs(ranks, left, a, right, b, width, origin):
    lanes = ([], [])
    for offset in range(width):
        i, j = a + offset, b + offset
        x, y = (i - origin) % 2, (j - origin) % 2
        left_start, right_start = i - x, j - y
        if not (a <= left_start < a + width - 1 and
                b <= right_start < b + width - 1):
            continue
        first = ranks[left][left_start:left_start + 2]
        second = ranks[right][right_start:right_start + 2]
        if min(left_start, right_start) >= origin and len(first) == len(second) == 2:
            lanes[x].append((i, j, first, second))
    return lanes


def independent_pairs(ranks, left, a, right, b, width, origin):
    def cover(name, start):
        covered = {}
        values = ranks[name]
        for i in range(origin, len(values) - 1, 2):
            if start <= i and i + 1 < start + width:
                covered[i - start] = (0, values[i:i + 2])
                covered[i + 1 - start] = (1, values[i:i + 2])
        return covered

    left_coverage, right_coverage = cover(left, a), cover(right, b)
    lanes = ([], [])
    for i in sorted(left_coverage.keys() & right_coverage.keys()):
        (lane, first), (_, second) = left_coverage[i], right_coverage[i]
        lanes[lane].append((a + i, b + i, first, second))
    return lanes


def primary_relation(cells):
    left_codes = [canonical_labels(project(cell[2], d) for cell in cells) for d in range(P + 1)]
    right_codes = [canonical_labels(project(cell[3], d) for cell in cells) for d in range(P + 1)]
    right_by_code = {}
    for direction, code in enumerate(right_codes):
        right_by_code.setdefault(code, []).append(direction)
    return {(a, b) for a, code in enumerate(left_codes) for b in right_by_code.get(code, ())}


def annihilator_mask(first, second):
    a, b = ((x - y) % P for x, y in zip(first, second))
    if b:
        return 1 << ((-a * INVERSES[b]) % P)
    if a:
        return 1 << P
    return ALL_DIRECTIONS


def collision_signatures(cells, column):
    signatures = [0] * len(DIRECTIONS)
    for index, (first, second) in enumerate(combinations(cells, 2)):
        mask = annihilator_mask(first[column], second[column])
        if mask == ALL_DIRECTIONS:
            for d in range(P + 1):
                signatures[d] |= 1 << index
        else:
            signatures[mask.bit_length() - 1] |= 1 << index
    return signatures


def audit_relation(cells):
    left, right = collision_signatures(cells, 2), collision_signatures(cells, 3)
    return {(i, j) for i in range(P + 1) for j in range(P + 1) if left[i] == right[j]}


def witness(cells, left_d, right_d):
    for first, second in combinations(cells, 2):
        left_same = project(first[2], left_d) == project(second[2], left_d)
        right_same = project(first[3], right_d) == project(second[3], right_d)
        if left_same != right_same:
            assert bool(annihilator_mask(first[2], second[2]) & (1 << left_d)) == left_same
            assert bool(annihilator_mask(first[3], second[3]) & (1 << right_d)) == right_same
            return {"positions": (first[:2], second[:2]), "glyph_rank_pairs": (first[2:], second[2:]),
                    "directions": (left_d, right_d), "left_same": left_same}
    raise AssertionError("A rejected equality kernel needs a contradiction")


def minimum_even_subsets(rows):
    for size in range(1, len(rows) + 1):
        minimal = []
        for subset in combinations(rows, size):
            mixed = PAIR_MENU - AXIS_PAIRS
            for row in subset:
                mixed &= row["allowed"]
                if not mixed:
                    minimal.append([item["id"] for item in subset])
                    break
        if minimal:
            return minimal
    return []


def screen(ranks, windows, origin, audit_ranks, capture=False):
    rows = []
    for label, left, a, right, b, width in windows:
        primary = source_pairs(ranks, left, a, right, b, width, origin)
        audit = independent_pairs(audit_ranks, left, a, right, b, width, origin)
        assert primary == audit
        relations = [primary_relation(cells) for cells in primary]
        assert relations == [audit_relation(cells) for cells in audit]
        even = (b - a) % 2 == 0
        if even:
            allowed = {(x, y) for x, y in PAIR_MENU if (x, x) in relations[0] and (y, y) in relations[1]}
        else:
            allowed = {(x, y) for x, y in PAIR_MENU if (x, y) in relations[0] and (y, x) in relations[1]}
        rows.append({"id": label, "bodies": [left, right], "even": even, "allowed": allowed,
                     "cells": primary, "relations": relations})

    even_rows = [row for row in rows if row["even"]]
    results = {}
    for slope, tested_rows in ((1, rows), (-1, even_rows)):
        scores = Counter()
        for row in tested_rows:
            scores.update(row["allowed"])
        survivors = {pair for pair in PAIR_MENU if scores[pair] == len(tested_rows)}
        mixed = PAIR_MENU - AXIS_PAIRS
        best = max(scores[pair] for pair in mixed)
        results[slope] = {
            "tested_rows": len(tested_rows), "survivors": sorted(survivors),
            "genuinely_mixed_survivors": len(survivors & mixed),
            "best_genuinely_mixed_row_count": best,
            "best_genuinely_mixed_pairs": sorted(pair for pair in mixed if scores[pair] == best),
            "coordinate_only_scores": [
                {"directions": pair, "rows": [row["id"] for row in tested_rows if pair in row["allowed"]]}
                for pair in sorted(AXIS_PAIRS)
            ],
        }

    receipt = {"origin": origin, "slopes": results}
    if capture:
        receipt["rows"] = [
            {"id": row["id"], "even": row["even"], "eligible_by_lane": list(map(len, row["cells"])),
             "allowed_pairs": len(row["allowed"]),
             "allowed_mixed_pairs": len(row["allowed"] - AXIS_PAIRS)}
            for row in rows
        ]
        receipt["minimum_even_row_subsets_excluding_genuine_mixing"] = minimum_even_subsets(even_rows)
        receipt["even_direction_failures"] = []
        for lane in range(2):
            for direction in range(P + 1):
                for row in even_rows:
                    if (direction, direction) not in row["relations"][lane]:
                        receipt["even_direction_failures"].append({
                            "id": row["id"], "bodies": row["bodies"], "lane": lane,
                            "witness": witness(row["cells"][lane], direction, direction),
                        })
                        break
        receipt["odd_pair_failures_after_even_screen"] = []
        even_survivors = set(results[-1]["survivors"])
        for pair in sorted(even_survivors - set(results[1]["survivors"])):
            for row in rows:
                if row["even"] or pair in row["allowed"]:
                    continue
                for lane in range(2):
                    d, e = pair[lane], pair[1 - lane]
                    if (d, e) not in row["relations"][lane]:
                        receipt["odd_pair_failures_after_even_screen"].append({
                            "id": row["id"], "bodies": row["bodies"], "lane": lane, "pair": pair,
                            "witness": witness(row["cells"][lane], d, e),
                        })
                        break
                break
    return receipt


def normalize(row, prime):
    a, b = row
    return (1, b * pow(a, -1, prime) % prime) if a else (0, 1)


def small_control():
    counts = Counter()
    for a, b, c, d in product(range(3), repeat=4):
        if (a * d - b * c) % 3:
            normalized = (normalize((a, b), 3), normalize((c, d), 3))
            assert normalized[0] != normalized[1]
            counts[normalized] += 1
    assert len(counts) == 12 and set(counts.values()) == {4} and sum(counts.values()) == 48
    return {"F3_matrices": 81, "invertible": 48, "ordered_directions": 12}


def source_ranks(windows, rng):
    parent = {}
    for name, size in zip(trial.NAMES, trial.plants.LENGTHS):
        for index in range(size):
            parent[name, index] = (name, index)

    def component(cell):
        while parent[cell] != cell:
            cell = parent[cell]
        return cell

    for _, left, a, right, b, width in windows:
        for i in range(width):
            parent[component((left, a + i))] = component((right, b + i))
    labels = {root: rng.randrange(P) for root in sorted(set(map(component, parent)))}
    return {name: [labels[component((name, i))] for i in range(size)]
            for name, size in zip(trial.NAMES, trial.plants.LENGTHS)}


def inverse_directions(matrix):
    (a, b), (c, d) = matrix
    assert (a * d - b * c) % P != 0
    rows = normalize((d, -b), P), normalize((-c, a), P)
    return tuple(DIRECTIONS.index(row) for row in rows)


def build_plant(seed, windows, origin, slope, matrix):
    rng = random.Random(seed)
    source = source_ranks(windows, rng)
    strips = (list(range(P)), list(range(P)))
    for strip in strips:
        rng.shuffle(strip)
    coded = {}
    for name, cells in source.items():
        phase = rng.randrange(P)
        output = [cells[0]] if origin else []
        for t, i in enumerate(range(origin, len(cells) - 1, 2)):
            u = strips[0][(cells[i] + t + phase) % P]
            v = strips[1][(cells[i + 1] + slope * t + phase) % P]
            output.extend((a * u + b * v) % P for a, b in matrix)
        if len(output) < len(cells):
            t = (len(cells) - origin) // 2
            output.append(strips[0][(cells[-1] + t + phase) % P])
        assert len(output) == len(cells)
        coded[name] = output
    return coded


def plant_checks(windows):
    stream = random.Random(trial.MASTER_SEED)
    for _ in range(trial.NULL_COUNT + 199):
        stream.getrandbits(64)
    records = []
    for origin, slope, mixed in product((0, 1), (1, -1), (False, True)):
        seed = stream.getrandbits(64)
        coordinate_matrix = ((0, 1), (1, 0)) if origin else ((1, 0), (0, 1))
        matrix = ((1, 1), (1, 2)) if mixed else coordinate_matrix
        directions = inverse_directions(matrix)
        coded = build_plant(seed, windows, origin, slope, matrix)
        result = screen(coded, windows, origin, coded)
        assert directions in result["slopes"][slope]["survivors"]
        records.append({
            "seed": seed, "origin": origin, "slope": slope, "matrix": matrix,
            "supplied_directions": directions,
            "survivor_count": len(result["slopes"][slope]["survivors"]),
            "genuinely_mixed_survivors": result["slopes"][slope]["genuinely_mixed_survivors"],
        })
    return records


def main():
    start = trial.utc()
    timer = time.perf_counter()
    small = small_control()
    windows = trial.read_atlas()
    plants = plant_checks(windows)
    primary = json.loads((trial.RESULTS / "trial.json").read_text(encoding="utf-8"))
    csv_bytes, json_bytes = trial.CSV.read_bytes(), trial.JSON.read_bytes()
    for path, data in ((trial.CSV, csv_bytes), (trial.JSON, json_bytes),
                       (trial.ATLAS, trial.ATLAS.read_bytes())):
        assert trial.digest(data) == primary["inputs_sha256"][str(path.relative_to(trial.ROOT))]
    sequences = trial.read_eye(csv_bytes)
    physical = replay.read_physical(csv_bytes, json_bytes)
    chart = primary["chart"]
    ranks = {name: [chart.index(x) for x in values[1:]] for name, values in sequences.items()}
    audit_ranks = {
        name: [chart.index(slot["value"]) for slot in slots[1:]]
        for name, (_, slots, _) in physical.items()
    }
    results = [screen(ranks, windows, origin, audit_ranks, capture=True) for origin in (0, 1)]
    receipt = {
        "started_utc": start, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/projective.py",
        "directions": DIRECTIONS, "ordered_pairs_per_origin": len(PAIR_MENU),
        "small_control": small, "plants": plants, "eye": results,
    }
    trial.save_json(trial.RESULTS / "projective.json", receipt)
    print(json.dumps({key: receipt[key] for key in
                      ("started_utc", "complete_utc", "runtime_seconds", "small_control", "plants")},
                     indent=2))
    for row in results:
        print(json.dumps({key: row[key] for key in
                          ("origin", "slopes", "minimum_even_row_subsets_excluding_genuine_mixing")}))


if __name__ == "__main__":
    main()
