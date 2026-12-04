#!/usr/bin/env python3
"""Independent W303 physical enumeration and full score replay."""

import csv
import hashlib
import json
import random
import re
import subprocess
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
RESULTS = ROOT / "results/work/W303"
GENERATED = ROOT / "generated/work_W303"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
INPUT = ROOT / "data/derived/messages.json"
CSV = ROOT / "data/derived/trigrams.csv"
TRAIN, HOLD = ("P03", "P06", "P07", "P08"), ("P01", "P02", "P09", "P18")
RAW_NAME = {
    "east1": "E1", "west1": "W1", "east2": "E2", "west2": "W2", "east3": "E3",
    "west3": "W3", "east4": "E4", "west4": "W4", "east5": "E5",
}


def stamp():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def integer(triple):
    return int("".join(map(str, triple)), base=5)


def triple(code):
    return tuple(map(int, (str(code // 25), str((code % 25) // 5), str(code % 5))))


def digest(value):
    as_text = json.dumps(value, sort_keys=True, separators=(",", ":"))
    return hashlib.sha256(as_text.encode()).hexdigest()


def serialized(value):
    return json.loads(json.dumps(value))


def read_native():
    source = json.loads(INPUT.read_text())["messages"]
    with CSV.open(newline="") as stream:
        numeric = {
            (row["message"], int(row["index"])): row for row in csv.DictReader(stream)
        }
    panels, orientations, coordinates, metrics = {}, {}, {}, {}
    # Classify each individual pupil by the column residue and physical row.
    # This is deliberately separate from both digit unpacking and the main CSV path.
    address = (((0, 0), (0, 1), (1, 2)), ((0, 2), (1, 1), (1, 0)))
    for raw, short in RAW_NAME.items():
        message = source[raw]
        rows = message["rows"]
        assert "".join("".join(map(str, line)) + "5" for line in rows) == message["rendered_stream"]
        indexed = defaultdict(dict)
        for r, line in enumerate(rows):
            for c, pupil in enumerate(line):
                face, slot = address[r % 2][c % 3]
                key = r // 2, c // 3, face
                assert slot not in indexed[key] and 0 <= pupil <= 4
                indexed[key][slot] = ((r, c), pupil)
        values, faces, cells = [], [], []
        for i, key in enumerate(sorted(indexed)):
            assert sorted(indexed[key]) == [0, 1, 2]
            coords, digits = zip(*(indexed[key][slot] for slot in range(3)))
            face = ("up", "down")[key[2]]
            archived = message["trigrams"][i]
            csv_row = numeric.pop((raw, i))
            assert archived == {
                "index": i, "row_pair": key[0], "type": face, "coordinates": [list(x) for x in coords],
                "digits": list(digits), "value": integer(digits),
            }
            assert (int(csv_row["row_pair"]), csv_row["type"], csv_row["digits_base5"], int(csv_row["value"])) == (
                key[0], face, "".join(map(str, digits)), integer(digits),
            )
            values.append(digits)
            faces.append(key[2])
            cells.append(coords)
        assert [integer(ds) for ds in values] == message["values"]
        assert len(values) * 3 == sum(map(len, rows))
        panels[short], orientations[short], coordinates[short] = values[1:], faces[1:], cells[1:]
        metrics[short] = {"raw_triangles": len(values), "pupils": len(values) * 3,
                          "frame": integer(values[0]), "body_length": len(values) - 1}
    assert not numeric
    return panels, orientations, coordinates, metrics


def atlas_rows(selected=TRAIN + HOLD):
    pattern = r"^\| (P\d+) \| (\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\)"
    return {
        row: ((left, int(l0), int(l1)), (right, int(r0), int(r1)))
        for row, left, l0, l1, right, r0, r1 in re.findall(pattern, ATLAS.read_text(), re.M)
        if selected is None or row in selected
    }


def raw_pairs(rows, panels, width=4, hold_width=None, train=TRAIN):
    catalogue = {}
    for row, ((a, lo, hi), (b, ro, ri)) in rows.items():
        pairs = []
        extent = hold_width if row not in train and hold_width is not None else width
        for i in range(-extent, hi - lo + extent):
            if 0 <= i < hi - lo:
                continue
            j, k = lo + i, ro + i
            if min(j, k) < 24 or j >= len(panels[a]) or k >= len(panels[b]):
                continue
            flank = "left" if i < 0 else "right"
            offset = i if flank == "left" else lo + i - hi
            pairs.append((flank, offset, (a, j), (b, k)))
        catalogue[row] = pairs
    return catalogue


def mask(rows, panels, width=4, hold_width=None, train=TRAIN, hold=HOLD):
    unfiltered = raw_pairs(rows, panels, width, hold_width, train)
    keep, remove = {}, {}
    for subset in (train, hold):
        prior_pairs = {}
        for row in subset:
            keep[row], remove[row] = [], []
            for loc in unfiltered[row]:
                a, b = loc[2:]
                endpoints = frozenset((a, b))
                if subset == hold:
                    touches = any(
                        any(panel == n and begin <= i < end for n, begin, end in rows[training])
                        or any((panel, i) in ref[2:] for ref in unfiltered[training])
                        for panel, i in endpoints for training in train
                    )
                    if touches:
                        remove[row].append((loc, "training_overlap"))
                        continue
                if endpoints in prior_pairs:
                    remove[row].append((loc, f"duplicate_of_{prior_pairs[endpoints]}"))
                    continue
                prior_pairs[endpoints] = row
                keep[row].append(loc)
    return keep, remove


def get_disjoint(rows, hold=HOLD):
    result = []
    for position, left in enumerate(hold):
        for right in hold[position + 1:]:
            if all(x[0] != y[0] for x in rows[left] for y in rows[right]):
                result.append((left, right))
    return result


def cores(rows, panels, verify=True):
    result = {}
    for row, ((a, lo, hi), (b, ro, ri)) in rows.items():
        left, right = panels[a][lo:hi], panels[b][ro:ri]
        assert len(left) == len(right) == hi - lo == ri - ro
        if verify:
            for i, j in combinations(range(len(left)), 2):
                assert (left[i] == left[j]) == (right[i] == right[j])
        result[row] = list(zip(left, right))
    return result


def difference(left, right):
    if left is None:
        return None
    diff = tuple(i for i in range(3) if left[i] != right[i])
    if len(diff) == 1:
        i = diff[0]
        return i, left[i], right[i]
    return None


def observations(frozen_cores, locations, panels):
    result = {}
    for row, locations in locations.items():
        comparisons = []
        for side, offset, (a, i), (b, j) in locations:
            source, observed = panels[a][i], panels[b][j]
            expected = next((target for s, target in frozen_cores[row] if s == source), None)
            comparisons.append((side, offset, (a, i), (b, j), integer(source),
                                None if expected is None else integer(expected),
                                integer(observed), difference(expected, observed)))
        result[row] = comparisons
    return result


def score(obs, pairs, train=TRAIN, hold=HOLD):
    trained = sorted(record[-1] for row in train for record in obs[row] if record[-1] is not None)
    if trained:
        maximum = max(trained.count(rule) for rule in trained)
        selected = next(rule for rule in trained if trained.count(rule) == maximum)
        hits = tuple(sum(record[-1] == selected for record in obs[row]) for row in hold)
    else:
        selected, maximum, hits = None, 0, (0,) * len(hold)
    per_row = dict(zip(hold, hits))
    positive = [(a, b) for a, b in pairs if per_row[a] > 0 and per_row[b] > 0]
    return (selected, maximum, hits, sum(hits) if positive else 0), positive


def permutation_blocks(panels, orientations, rows):
    targets = sorted({legs[1][0] for legs in rows.values()})
    output = {}
    for panel in targets:
        sequence = panels[panel]
        catalogue = []
        for label in sorted(set(sequence)):
            indices = [i for i, actual in enumerate(sequence) if actual == label]
            core_positions = [range(lo, hi) for legs in rows.values() for src, lo, hi in legs if src == panel]
            if any(j in positions for positions in core_positions for j in indices):
                continue
            counts = tuple(sum(orientations[panel][j] == k for j in indices) for k in (0, 1))
            catalogue.append((counts, label))
        output[panel] = [
            [label for count, label in catalogue if count == stratum]
            for stratum in sorted({count for count, _ in catalogue})
        ]
        output[panel] = [same for same in output[panel] if len(same) > 1]
    return output


def null_iterator(panels, block, seed, count):
    # Same Random.shuffle specification, reconstructed with no shared implementation.
    randomizer = random.Random(seed)
    for _ in range(count):
        moved = dict(panels)
        for panel, classes in block.items():
            translation = {}
            for group in classes:
                names = group[:]
                randomizer.shuffle(names)
                translation.update(zip(group, names))
            moved[panel] = [translation.get(label, label) for label in panels[panel]]
        yield moved


def block_integer(block):
    return {p: [[integer(label) for label in group] for group in groups] for p, groups in block.items()}


def support(obs, pairs, hold=HOLD):
    counts = {row: sum(entry[5] is not None for entry in batch) for row, batch in obs.items()}
    holdout = sum(counts[row] for row in hold)
    available = [(left, right) for left, right in pairs if counts[left] and counts[right]]
    return {"counts": counts, "holdout_total": holdout, "eligible_pairs": available,
            "pass": holdout >= 8 and bool(available)}


def verify_draws(template, rows, kept, panels, orientations, seed, expected=None):
    core = cores(rows, panels)
    pairs = get_disjoint(rows)
    block = permutation_blocks(panels, orientations, rows)
    if expected is not None:
        assert block_integer(block) == expected
    obs = observations(core, kept, panels)
    selected, positive = score(obs, pairs)
    draws = []
    for moved in null_iterator(panels, block, seed, 399):
        assert cores(rows, moved, verify=False) == core
        draws.append(score(observations(core, kept, moved), pairs)[0])
    assert digest(draws) == template["digest"]
    assert {str(k): v for k, v in Counter(x[-1] for x in draws).items()} == template["histogram"]
    assert 1 + sum(item[-1] >= selected[-1] for item in draws) == template["numerator"]
    assert template["denominator"] == 400
    assert (len({item[-1] for item in draws} | {selected[-1]}) > 1) == template["sample_proves_mobility"]
    return obs, selected, positive


def replay_eye():
    eye = json.loads((RESULTS / "eye.json").read_text())
    panels, facing, coordinates, metrics = read_native()
    rows = atlas_rows()
    kept, removed = mask(rows, panels)
    assert serialized(kept) == eye["geometry"]["kept"]
    assert serialized(removed) == eye["geometry"]["removed"]
    assert serialized(get_disjoint(rows)) == eye["geometry"]["disjoint_pairs"]
    obs, chosen, positive = verify_draws(
        eye["null"], rows, kept, panels, facing, 3035000, eye["blocks"]
    )
    assert serialized(obs) == eye["observation"]["comparisons"]
    assert serialized(chosen) == eye["observation"]["selected"]
    assert serialized(positive) == eye["observation"]["positive_pairs"]
    assert serialized(support(obs, get_disjoint(rows))) == eye["observation"]["support"]
    train = Counter(entry[-1] for row in TRAIN for entry in obs[row] if entry[-1] is not None)
    assert serialized(sorted(train.items())) == eye["observation"]["train_rules"]
    arrivals = {}
    hold_potentials = {}
    for row, entries in obs.items():
        arrivals[row] = []
        possibilities = set()
        for side, offset, (a, i), (b, j), source, predicted, actual, rule in entries:
            assert source == integer(panels[a][i]) and actual == integer(panels[b][j])
            arrivals[row].append({
                "side": side, "offset": offset, "source_body_index": [a, i],
                "source_native_pupils": coordinates[a][i], "source_triplet": panels[a][i],
                "target_body_index": [b, j], "target_native_pupils": coordinates[b][j],
                "predicted_target_triplet": None if predicted is None else triple(predicted),
                "actual_target_triplet": panels[b][j], "rule": rule,
            })
            if row in HOLD and predicted is not None:
                orbit = next((g for g in eye["blocks"][b] if actual in g), [actual])
                possibilities.update(diff for g in orbit
                                     if (diff := difference(triple(predicted), triple(g))) is not None)
        if row in HOLD:
            hold_potentials[row] = possibilities
    shared = [(a, b, sorted(hold_potentials[a] & hold_potentials[b])) for a, b in get_disjoint(rows)]
    assert serialized(shared) == eye["zero_certificate"]["shared_rules_on_disjoint_rows_upper_bound"]
    return {"panels": metrics, "raw_pupils": sum(x["pupils"] for x in metrics.values()),
            "raw_triangles": sum(x["raw_triangles"] for x in metrics.values()),
            "csv_sha256": hashlib.sha256(CSV.read_bytes()).hexdigest(),
            "messages_sha256": hashlib.sha256(INPUT.read_bytes()).hexdigest(),
            "scored_physical_coordinates": arrivals, "shared_attainable_rules_upper_bound": shared,
            "null_vectors_replayed": 399}


def replay_plants():
    controls = json.loads((RESULTS / "plants.json").read_text())
    fixtures = json.loads((GENERATED / "plant_packets.json").read_text())
    variants = Counter()
    assert len(fixtures) == len(controls["pairs"])
    for fixture, reported in zip(fixtures, controls["pairs"]):
        case = fixture["case"]
        assert case == reported["case"]
        rows, kept = fixture["rows"], fixture["kept"]
        for name, offset in (("positive", 3033200), ("arbitrary", 3034200)):
            panels = {p: list(map(triple, seq)) for p, seq in fixture[name].items()}
            facing = fixture["orientation"]
            assert all(a != b for seq in panels.values() for a, b in zip(seq, seq[1:]))
            obs, choice, positives = verify_draws(
                reported[name]["null"], rows, kept, panels, facing, offset + case,
            )
            assert serialized(choice) == reported[name]["selected"]
            assert serialized(positives) == reported[name]["positive_pairs"]
            assert serialized(support(obs, get_disjoint(rows))) == reported["support"]
            assert digest(obs) == fixture[f"{name}_comparison_digest"]
            targets = 0
            for row, placements in fixture["placements"].items():
                eligible = {(item[2][1], item[3][1]): item for item in obs[row]}
                for i, j, expected, changed in placements:
                    hit = eligible[i, j]
                    assert hit[5] == expected != hit[6]
                    if name == "positive":
                        assert hit[6] == changed and serialized(hit[-1]) == fixture["true_rule"]
                    targets += 1
            assert targets == reported["changed_sites"]
            variants[name] += 1
    return {"pair_count": len(fixtures), "variants": variants,
            "null_vectors_replayed": 399 * sum(variants.values())}


def run():
    start, tick = stamp(), perf_counter()
    eye = replay_eye()
    plants = replay_plants()
    result = {"started_utc": start, "finished_utc": stamp(), "wall_seconds": perf_counter() - tick,
              "eye": eye, "plants": plants}
    (RESULTS / "replay.json").write_text(json.dumps(result, indent=2, sort_keys=True) + "\n")
    print({k: result[k] for k in ("wall_seconds", "plants")})
    print({k: eye[k] for k in ("raw_pupils", "raw_triangles", "null_vectors_replayed")})


if __name__ == "__main__":
    run()
