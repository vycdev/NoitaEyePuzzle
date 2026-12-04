"""Frozen W267 selector, supplied-chart controls, and Eye receipt."""

import argparse
import csv
import gzip
import hashlib
import json
import random
import re
import subprocess
import time
from collections import Counter
from itertools import combinations
from pathlib import Path
from typing import NamedTuple


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W267"
GENERATED = ROOT / "generated/work_W267"
NOTE = ROOT / "notes/work/WORK_W267.md"
ATLAS = ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = ROOT / "data/derived/trigrams.csv"
JSON = ROOT / "data/derived/messages.json"
NAMES = ("E1", "W1", "E2", "W2", "E3", "W3", "E4", "W4", "E5")
FULL_NAMES = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
FRAMES = (50, 80, 36, 76, 63, 34, 27, 77, 33)
PERIODS = (3, 5, 7)
ZERO = (0,) * 9
NULL_DRAWS = 399
ARMS = ("plant", "phase_blind", "no_double")


class Leg(NamedTuple):
    name: str
    source: int
    source_start: int
    target: int
    target_start: int
    width: int


class Edge(NamedTuple):
    leg: str
    source: tuple
    target: tuple


class Arrow(NamedTuple):
    edge: Edge
    glyph: int
    destination: int


class Split(NamedTuple):
    edges: tuple
    raw: int
    masked: int
    duplicates: int


class Observations(NamedTuple):
    pairs: tuple
    breaks: tuple


def date_utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def digest(value):
    return hashlib.sha256(json.dumps(value, separators=(",", ":")).encode()).hexdigest()


def write_json(name, data):
    path = OUT / name
    temp = path.with_suffix(".tmp")
    temp.write_text(json.dumps(data, indent=2) + "\n")
    temp.replace(path)


def read_atlas():
    pattern = re.compile(r"^\| (P\d{2}) \| ([EW]\d) \[(\d+),(\d+)\) / ([EW]\d) \[(\d+),(\d+)\)")
    legs = []
    for line in ATLAS.read_text().splitlines():
        match = pattern.match(line)
        if match is None:
            continue
        name, source, start, stop, target, target_start, target_stop = match.groups()
        start, stop, target_start, target_stop = map(int, (start, stop, target_start, target_stop))
        source, target = NAMES.index(source), NAMES.index(target)
        assert 0 <= start < stop <= LENGTHS[source]
        assert 0 <= target_start < target_stop <= LENGTHS[target]
        assert stop - start == target_stop - target_start
        legs.append(Leg(name, source, start, target, target_start, stop - start))
    assert [leg.name for leg in legs] == [f"P{i:02}" for i in range(1, 19)]
    return legs


def flatten(legs):
    for leg in legs:
        for offset in range(leg.width):
            yield Edge(leg.name, (leg.source, leg.source_start + offset),
                       (leg.target, leg.target_start + offset))


def split_edges(legs, excluded=frozenset()):
    distinct = set()
    edges = []
    raw = masked = duplicates = 0
    for edge in flatten(legs):
        raw += 1
        if edge.source in excluded or edge.target in excluded:
            masked += 1
            continue
        coordinates = frozenset((edge.source, edge.target))
        if coordinates in distinct:
            duplicates += 1
            continue
        distinct.add(coordinates)
        edges.append(edge)
    return Split(tuple(edges), raw, masked, duplicates)


def split_layout(training, held):
    train = split_edges(training)
    occupied = {cell for edge in train.edges for cell in (edge.source, edge.target)}
    return train, split_edges(held, occupied)


def read_eye():
    archive = json.loads(JSON.read_text())
    assert archive["orientation_labels"][0] == "center"
    seen = {name: [] for name in FULL_NAMES}
    with CSV.open(newline="") as handle:
        for record in csv.DictReader(handle):
            name, index = record["message"], int(record["index"])
            assert index == len(seen[name])
            msg = archive["messages"][name]
            triangle = msg["trigrams"][index]
            coordinates = triangle["coordinates"]
            digits = tuple(msg["rows"][row][col] for row, col in coordinates)
            glyph = int(record["value"])
            assert digits == tuple(triangle["digits"]) == tuple(map(int, record["digits_base5"]))
            assert int(record["row_pair"]) == triangle["row_pair"] and record["type"] == triangle["type"]
            assert glyph == triangle["value"] == msg["values"][index] == int(record["digits_base5"], 5)
            assert (digits[0] == 0) == (glyph < 25)
            seen[name].append(glyph)
    assert tuple(seen[name][0] for name in FULL_NAMES) == FRAMES
    assert all(values[1] == 66 for values in seen.values())
    bodies = tuple(tuple(seen[name][1:]) for name in FULL_NAMES)
    assert tuple(map(len, bodies)) == LENGTHS and set.union(*map(set, bodies)) == set(range(83))
    assert all(all(a != b for a, b in zip(body, body[1:])) for body in bodies)
    return bodies


def observe(bodies, edges):
    pairs, breaks = [], []
    for edge in edges:
        source, source_index = edge.source
        target, target_index = edge.target
        glyph, destination = bodies[source][source_index], bodies[target][target_index]
        if glyph < 25 and destination < 25:
            pairs.append(Arrow(edge, glyph, destination))
        elif (glyph < 25) != (destination < 25):
            breaks.append(Arrow(edge, glyph, destination))
    return Observations(tuple(pairs), tuple(breaks))


def arrow_key(arrow, period, origins):
    source, index = arrow.edge.source
    target, target_index = arrow.edge.target
    return (index + origins[source]) % period, (target_index + origins[target]) % period, arrow.glyph


def train(observed, period, origins):
    mapping = {}
    repeats = equal = off_repeats = 0
    identity_errors, map_errors = [], []
    for arrow in observed.pairs:
        key = arrow_key(arrow, period, origins)
        p, q, glyph = key
        if p == q:
            equal += 1
            if glyph != arrow.destination:
                identity_errors.append(arrow)
        if key in mapping:
            repeats += 1
            off_repeats += (p != q)
            if mapping[key].destination != arrow.destination:
                map_errors.append((key, mapping[key], arrow))
        else:
            mapping[key] = arrow
    return {"map": mapping, "repeats": repeats, "off_repeats": off_repeats, "equal": equal,
            "identity_errors": identity_errors, "map_errors": map_errors}


def panel_pair(edge):
    return tuple(sorted((edge.source[0], edge.target[0])))


def independent(edges):
    first = wide = None
    for one, two in combinations(edges, 2):
        a, b = panel_pair(one), panel_pair(two)
        if a == b or {one.source, one.target} & {two.source, two.target}:
            continue
        if first is None:
            first = (one, two)
        if len(set(a + b)) == 4:
            wide = (one, two)
            break
    return first, wide


def transfer(observed, period, origins, mapping):
    equal, mapped, support = [], [], []
    identity_errors, map_errors = [], []
    off_mapped = 0
    for arrow in observed.pairs:
        key = arrow_key(arrow, period, origins)
        diagonal = key[0] == key[1]
        if diagonal:
            equal.append(arrow)
            if arrow.glyph != arrow.destination:
                identity_errors.append(arrow)
        if key in mapping:
            mapped.append(arrow)
            off_mapped += not diagonal
            if arrow.destination != mapping[key].destination:
                map_errors.append((key, mapping[key], arrow))
        if diagonal or key in mapping:
            support.append(arrow.edge)
    first, wide = independent(support)
    score = None
    if len(equal) >= 8 and len(mapped) >= 8 and first and not (
            observed.breaks or identity_errors or map_errors):
        score = (min(len(equal), len(mapped)), len(equal) + len(mapped))
    return {"equal": equal, "mapped": mapped, "off_mapped": off_mapped, "pairs": sorted(set(map(panel_pair, support))),
            "independent": first, "four_bodies": wide, "identity_errors": identity_errors, "map_errors": map_errors,
            "score": score}


def selection(training, train_breaks):
    legal = [period for period, row in training.items()
             if not (train_breaks or row["identity_errors"] or row["map_errors"])]
    return min(legal, key=lambda period: (-training[period]["repeats"], period), default=None)


def assess(training, held, origins):
    # Membership is invariant to changes of origin. It vetoes every candidate.
    if training.breaks:
        return None, None
    scores = {period: train(training, period, origins) for period in PERIODS}
    period = selection(scores, training.breaks)
    if period is None:
        return period, None
    return period, transfer(held, period, origins, scores[period]["map"])["score"]


def draw_origins(seed):
    rng = random.Random(seed)
    return [tuple(rng.randrange(105) for _ in NAMES) for _ in range(NULL_DRAWS)]


def tail(training, held, origins, observed_score):
    scores = [assess(training, held, shift) for shift in origins]
    ge = sum(observed_score is None or (value is not None and value >= observed_score)
             for _, value in scores)
    return {"inclusive": 1 + ge, "denominator": len(scores) + 1,
            "nominees": dict(Counter(str(period) for period, _ in scores)),
            "passes": sum(value is not None for _, value in scores), "scores_sha256": digest(scores)}


def raw_summary(split):
    return {"raw": split.raw, "masked": split.masked, "duplicates": split.duplicates,
            "unique": len(split.edges), "by_leg": dict(Counter(edge.leg for edge in split.edges))}


def render_training(row, include_map=False):
    data = {field: row[field] for field in ("repeats", "off_repeats", "equal", "identity_errors", "map_errors")}
    data["unique_keys"] = len(row["map"])
    if include_map:
        data["map"] = sorted(row["map"].items())
    return data


def render_transfer(row):
    result = dict(row)
    result["equal"] = len(row["equal"])
    result["mapped"] = len(row["mapped"])
    return result


def run_eye():
    started, tick = date_utc(), time.monotonic()
    legs = read_atlas()
    training, held = split_layout(legs[:9], legs[9:])
    bodies = read_eye()
    observed_train = observe(bodies, training.edges)
    train_rows = {period: train(observed_train, period, ZERO) for period in PERIODS}
    nominee = selection(train_rows, observed_train.breaks)
    seal = {"when": date_utc(), "nominee": nominee, "train": raw_summary(training),
            "membership_breaks": observed_train.breaks, "both_center": len(observed_train.pairs),
            "periods": {p: render_training(row, True) for p, row in train_rows.items()}}
    write_json("eye_train_seal.json", seal)

    observed_held = observe(bodies, held.edges)
    held_rows = {period: transfer(observed_held, period, ZERO, train_rows[period]["map"]) for period in PERIODS}
    score = None if nominee is None else held_rows[nominee]["score"]
    origins = draw_origins(267214100)
    output = {"started": started, "seal_sha256": sha(OUT / "eye_train_seal.json"),
              "bodies_sha256": digest(bodies), "input_sha256": {str(path.relative_to(ROOT)): sha(path)
                                                               for path in (ATLAS, CSV, JSON)},
              "nominee": nominee, "score": score, "origin_seed": 267214100, "origins_sha256": digest(origins),
              "null": tail(observed_train, observed_held, origins, score),
              "hold": raw_summary(held), "hold_both_center": len(observed_held.pairs),
              "hold_membership_breaks": observed_held.breaks,
              "hold_unique_edges": held.edges,
              "hold_period_diagnostics": {p: render_transfer(row) for p, row in held_rows.items()},
              "finished": date_utc(), "seconds": time.monotonic() - tick}
    write_json("eye.json", output)
    print(json.dumps({k: output[k] for k in ("nominee", "null", "hold", "seconds")}))


def synthetic_legs():
    legs = []
    for turn, start in enumerate((8, 43, 113, 148)):
        offsets = (0, 1, 3, 5) if turn % 2 == 0 else (0, 1, 7, 2)
        for index, shift in enumerate(offsets):
            source = 2 * index + turn % 2
            legs.append(Leg(f"S{len(legs) + 1:02}", source, start, source + 1, start + shift, 24))
    return legs


def deranged_slots(rng, body):
    in_class = [i for i, glyph in enumerate(body) if glyph < 25]
    outside = [i for i, glyph in enumerate(body) if glyph >= 25]
    a, b = [body[i] for i in in_class], [body[i] for i in outside]
    for attempts in range(1, 16_385):
        rng.shuffle(a)
        rng.shuffle(b)
        trial = list(body)
        for slot, glyph in zip(in_class, a):
            trial[slot] = glyph
        for slot, glyph in zip(outside, b):
            trial[slot] = glyph
        if all(x != y for x, y in zip(trial, trial[1:])):
            return trial, attempts
    raise RuntimeError("no-double sampler capped at 16,384 proposals")


def synthetic_case(case, legs):
    period = PERIODS[case % 3]
    rng = random.Random(267214200 + case)
    names = list(range(25))
    outside = list(range(25, 83))
    rng.shuffle(names)
    moved = names[:25 - 25 % period]
    base = list(range(25))
    for start in range(0, len(moved), period):
        cycle = moved[start:start + period]
        for glyph, successor in zip(cycle, cycle[1:] + cycle[:1]):
            base[glyph] = successor
    powers = [list(range(25))]
    for _ in range(1, period):
        powers.append([base[glyph] for glyph in powers[-1]])
    plants = [[None] * 180 for _ in NAMES]
    blind = [[None] * 180 for _ in NAMES]
    leg_charts = []
    for leg in legs:
        shift = (leg.target_start - leg.source_start) % period
        blind_shift = 0 if shift == 0 else rng.randrange(1, period)
        rest = rng.sample(outside, len(outside))
        leg_charts.append((shift, blind_shift, rest))
        previous = (None, None, None)
        for position in range(leg.width):
            alphabet = moved if rng.random() < 0.62 else outside
            while True:
                x = rng.choice(alphabet)
                y, z = (powers[shift][x], powers[blind_shift][x]) if x < 25 else (rest[x - 25],) * 2
                if all(new != old for new, old in zip((x, y, z), previous)):
                    break
            plants[leg.source][leg.source_start + position] = x
            blind[leg.source][leg.source_start + position] = x
            plants[leg.target][leg.target_start + position] = y
            blind[leg.target][leg.target_start + position] = z
            previous = (x, y, z)
    for one, two in zip(plants, blind):
        for position in range(len(one)):
            if one[position] is not None:
                continue
            used = set(one[max(0, position - 1):position + 2] + two[max(0, position - 1):position + 2])
            glyph = rng.choice([glyph for glyph in range(83) if glyph not in used])
            one[position] = two[position] = glyph
    shuffles = [deranged_slots(rng, body) for body in plants]
    controls, attempts = zip(*shuffles)
    packets = (plants, blind, controls)
    metadata = {"period": period, "base": base, "leg_charts": leg_charts, "attempts": attempts,
                "packet_sha256": list(map(digest, packets))}
    return packets, metadata


def run_calibration():
    started, tick = date_utc(), time.monotonic()
    legs = synthetic_legs()
    training, held = split_layout(legs[:8], legs[8:])
    rows = []
    carriers = []
    sealed_training = []
    for case in range(24):
        packets, metadata = synthetic_case(case, legs)
        carriers.append(packets)
        arms = {}
        sealed_arms = {}
        for arm, packet in zip(ARMS, packets):
            observed_train = observe(packet, training.edges)
            train_rows = {period: train(observed_train, period, ZERO) for period in PERIODS}
            arms[arm] = {"nominee": selection(train_rows, observed_train.breaks),
                         "train_map_sha256": digest({p: render_training(row, True) for p, row in train_rows.items()})}
            sealed_arms[arm] = observed_train, train_rows
        sealed_training.append(sealed_arms)
        rows.append({"case": case, "metadata": metadata, "arms": arms})
    write_json("calibration_train_seal.json", {"when": date_utc(), "maps": [row["arms"] for row in rows]})
    carrier_path = GENERATED / "calibration_packets.json.gz"
    GENERATED.mkdir(parents=True, exist_ok=True)
    carrier_path.write_bytes(gzip.compress(json.dumps(carriers, separators=(",", ":")).encode(), mtime=0))
    for row, packets, sealed_arms in zip(rows, carriers, sealed_training):
        case = row["case"]
        origins = draw_origins(267215200 + case)
        for arm, packet in zip(ARMS, packets):
            observed_train, train_rows = sealed_arms[arm]
            observed_held = observe(packet, held.edges)
            nominee = row["arms"][arm]["nominee"]
            diagnostic = None
            if nominee is not None:
                diagnostic = transfer(observed_held, nominee, ZERO, train_rows[nominee]["map"])
            score = diagnostic["score"] if diagnostic else None
            null = tail(observed_train, observed_held, origins, score)
            row["arms"][arm].update({"score": score, "null": null,
                                     "counts": None if diagnostic is None else {
                                         "equal": len(diagnostic["equal"]), "mapped": len(diagnostic["mapped"]),
                                         "off_mapped": diagnostic["off_mapped"],
                                         "identity_errors": len(diagnostic["identity_errors"]),
                                         "map_errors": len(diagnostic["map_errors"])},
                                     "call": score is not None and null["inclusive"] <= 20})
    exact = sum(row["arms"]["plant"]["call"] and row["arms"]["plant"]["nominee"] == row["metadata"]["period"]
                for row in rows)
    false = {arm: sum(row["arms"][arm]["call"] for row in rows) for arm in ARMS[1:]}
    result = {"started": started, "legs": legs, "train": raw_summary(training), "hold": raw_summary(held),
              "train_seal_sha256": sha(OUT / "calibration_train_seal.json"),
              "carriers": {"path": str(carrier_path.relative_to(ROOT)), "sha256": sha(carrier_path),
                           "bytes": carrier_path.stat().st_size},
              "exact": exact, "false": false, "qualified": exact >= 18 and max(false.values()) <= 2,
              "cases": rows, "finished": date_utc(), "seconds": time.monotonic() - tick}
    write_json("calibration.json", result)
    print(json.dumps({k: result[k] for k in ("exact", "false", "qualified", "seconds")}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("freeze", "calibration", "eye"))
    args = parser.parse_args()
    if args.stage == "freeze":
        write_json("freeze.json", {"when": date_utc(), "note_sha256": sha(NOTE), "screen_sha256": sha(Path(__file__)),
                                  "atlas_sha256": sha(ATLAS), "draws": NULL_DRAWS, "periods": PERIODS})
    elif args.stage == "calibration":
        run_calibration()
    else:
        assert (OUT / "calibration.json").exists(), "run the frozen qualification first"
        run_eye()


if __name__ == "__main__":
    main()
