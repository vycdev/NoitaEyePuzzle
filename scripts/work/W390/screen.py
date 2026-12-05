"""Freeze atlas geometry, qualify paired masks, then score the registered Eye menu."""

import argparse
import csv
import json
import random
import subprocess
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from itertools import combinations
from math import prod
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / "results/work/W390"
ATLAS = ROOT / "results/eye_passage_context_atlas_20261029/ATLAS.json"
CSV = ROOT / "data/derived/trigrams.csv"
PANELS = ("east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4", "east5")
SETS = ("left", "right", "joint")


@dataclass(frozen=True)
class Passage:
    id: str
    legs: tuple
    length: int
    repeats: int


def load(name):
    return json.loads((OUT / name).read_text())


def dump(name, data, start):
    data["utc"] = subprocess.check_output(
        ["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True
    ).strip()
    data["wall_seconds"] = round(perf_counter() - start, 6)
    (OUT / name).write_text(json.dumps(data, indent=2) + "\n")
    print(name, f"{data['wall_seconds']:.4f} s")


def short(name):
    return name[0].upper() + name[-1]


def atlas_rows():
    return json.loads(ATLAS.read_text())["rows"]


def passages(records):
    rows = []
    for row in records:
        legs = tuple((panel, *interval) for panel, interval in zip(row["bodies"], row["coordinates"]))
        assert len(legs) == 2 and legs[0][0] != legs[1][0]
        assert all(end - start == row["length"] for _, start, end in legs)
        repeats = row["length"] - row["distinct"]
        rows.append(Passage(row["id"], legs, row["length"], repeats))
    assert [row.id for row in rows] == [f"P{i:02}" for i in range(1, 19)]
    return rows


def read_carrier(with_values=False):
    geometry = {}
    values = {}
    with CSV.open(newline="") as handle:
        records = csv.DictReader(handle)
        for record in records:
            panel = short(record["message"])
            body = geometry.setdefault(panel, {"raw_length": 0, "starts": [], "last_pair": -1})
            raw_index = int(record["index"])
            pair = int(record["row_pair"])
            assert raw_index == body["raw_length"]
            if pair != body["last_pair"]:
                assert pair == body["last_pair"] + 1
                if pair:
                    body["starts"].append(raw_index - 1)
                body["last_pair"] = pair
            body["raw_length"] += 1
            if with_values and raw_index:
                values.setdefault(panel, []).append(int(record["value"]))
    assert tuple(geometry) == tuple(map(short, PANELS))
    return geometry, values


def maximum_sets(rows):
    conflicts = [0] * len(rows)
    pairs = []
    for (i, first), (j, second) in combinations(enumerate(rows), 2):
        if any(a == b and x < end and start < y
               for a, x, y in first.legs for b, start, end in second.legs):
            conflicts[i] |= 1 << j
            conflicts[j] |= 1 << i
            pairs.append([first.id, second.id])
    sizes = Counter({0: 1})
    valid = bytearray(1 << len(rows))
    valid[0] = 1
    largest = 0
    maximizers = []
    for subset in range(1, len(valid)):
        lowest = subset & -subset
        rest = subset ^ lowest
        if valid[rest] and not (conflicts[lowest.bit_length() - 1] & rest):
            valid[subset] = 1
            size = bin(subset).count("1")
            sizes[size] += 1
            if size > largest:
                largest = size
                maximizers.clear()
            if size == largest:
                maximizers.append([row.id for i, row in enumerate(rows) if subset & (1 << i)])
    return sorted(maximizers), sorted(pairs), dict(sorted(sizes.items()))


def exposures(row, geometry):
    sides = []
    for panel, start, end in row.legs:
        assert 0 <= start < end <= geometry[panel]["raw_length"] - 1
        starts = geometry[panel]["starts"]
        sides.append({i - start for i in range(start, end)
                      if any(abs(i - seam) <= 2 for seam in starts)})
    return dict(zip(SETS, map(sorted, [*sides, sides[0] & sides[1]])))


def setup(start):
    rows = passages(atlas_rows())
    geometry, _ = read_carrier()
    sets, conflicts, sizes = maximum_sets(rows)
    detail = {}
    for row in rows:
        detail[row.id] = dict(length=row.length, repeats=row.repeats, legs=row.legs,
                              exposed=exposures(row, geometry))
    dump("geometry.json", dict(
        radius=2, geometry=geometry, conflicts=conflicts, feasible_by_size=sizes,
        subset_menu=1 << len(rows), max_sets=sets, primary=sets[0], passages=detail,
    ), start)
    print("Maximum sets:", len(sets), "primary:", " ".join(sets[0]))


def rotate(columns, length, shift):
    return {(i + shift) % length for i in columns}


def orbit(columns, exposed, length):
    return [len(rotate(columns, length, shift) & exposed) for shift in range(length)]


def convolve(distributions):
    pooled = Counter({0: 1})
    for distribution in distributions:
        updated = Counter()
        for a, a_count in pooled.items():
            for b, b_count in distribution.items():
                updated[a + b] += a_count * b_count
        pooled = updated
    return [pooled[i] for i in range(max(pooled) + 1)]


def score(masks, exposed, lengths):
    hits = [len(mask & region) for mask, region in zip(masks, exposed)]
    counts = [Counter(orbit(mask, region, n)) for mask, region, n in zip(masks, exposed, lengths)]
    histogram = convolve(counts)
    total = sum(hits)
    denominator = prod(lengths)
    assert sum(histogram) == denominator
    numerator = sum(histogram[total:])
    contributors = sum(bool(hit) for hit in hits)
    capacity = sum(max(count) > 0 for count in counts)
    underexposed = capacity < 3 or histogram[-1] * 100 > denominator
    return dict(
        hits=hits, total=total, contributors=contributors, max_contributing_cores=capacity,
        max_score=len(histogram) - 1, max_score_mass=histogram[-1],
        null_numerator=numerator, null_denominator=denominator,
        p=numerator / denominator, null_histogram=histogram,
        null_orbits=[dict(sorted(count.items())) for count in counts],
        underexposed=underexposed, calls=numerator * 100 <= denominator and contributors >= 3,
    )


def signature(values):
    first = {}
    return [first.setdefault(value, i) for i, value in enumerate(values)]


def sample_plant(rng, length, count, exposed):
    eligible = set(range(2, length))
    near = eligible & exposed
    concentrated = set(rng.sample(sorted(near), min(count, len(near))))
    mask = concentrated | set(rng.sample(sorted(eligible - near), count - len(concentrated)))
    pattern = []
    for i in range(length):
        if i in mask:
            pattern.append(rng.choice(sorted(set(pattern) - {pattern[-1]})))
        else:
            pattern.append(i)
    legs = []
    for _ in range(2):
        names = rng.sample(range(83), length)
        legs.append([names[label] for label in pattern])
    for leg in legs:
        assert {i for i, first in enumerate(signature(leg)) if i != first} == mask
        assert all(a != b for a, b in zip(leg, leg[1:]))
    return mask, legs


def calibrate(start):
    geometry = load("geometry.json")
    rows = [geometry["passages"][pid] for pid in geometry["primary"]]
    lengths = [row["length"] for row in rows]
    exposed = [set(row["exposed"]["joint"]) for row in rows]
    packets = []
    for i in range(1, 17):
        plant_seed, uniform_seed = 3901000 + i, 3902000 + i
        plant_rng, uniform_rng = random.Random(plant_seed), random.Random(uniform_seed)
        masks, legs = zip(*(sample_plant(plant_rng, n, row["repeats"], region)
                            for n, row, region in zip(lengths, rows, exposed)))
        shifts = [uniform_rng.randrange(n) for n in lengths]
        uniform = [rotate(mask, n, shift) for mask, n, shift in zip(masks, lengths, shifts)]
        packets.append(dict(
            plant_seed=plant_seed, uniform_seed=uniform_seed, plants=legs,
            plant_masks=list(map(sorted, masks)), uniform_shifts=shifts,
            uniform_masks=list(map(sorted, uniform)), plant=score(masks, exposed, lengths),
            uniform=score(uniform, exposed, lengths),
        ))
    plants = sum(packet["plant"]["calls"] for packet in packets)
    uniforms = sum(packet["uniform"]["calls"] for packet in packets)
    dump("calibration.json", dict(
        packets=packets, plant_calls=plants, uniform_calls=uniforms,
        qualified=plants >= 12 and uniforms <= 1,
    ), start)
    print("Qualification calls:", plants, "plant and", uniforms, "uniform")


def evaluate(start):
    geometry = load("geometry.json")
    calibration = load("calibration.json")
    carrier, values = read_carrier(with_values=True)
    assert carrier == geometry["geometry"]
    records = atlas_rows()
    details = {}
    for row, record in zip(passages(records), records):
        legs = [values[panel][begin:end] for panel, begin, end in row.legs]
        pattern, other = map(signature, legs)
        assert pattern == other == signature(record["core_signature"])
        repeats = [i for i, previous in enumerate(pattern) if i != previous]
        assert len(repeats) == row.repeats
        exposed = geometry["passages"][row.id]["exposed"]
        details[row.id] = dict(
            repeats=repeats, partition=pattern,
            counts={key: len(set(repeats).intersection(exposed[key])) for key in SETS},
        )
    sets = []
    for group in geometry["max_sets"]:
        rows = [geometry["passages"][pid] for pid in group]
        lengths = [row["length"] for row in rows]
        masks = [set(details[pid]["repeats"]) for pid in group]
        results = {}
        for key in SETS:
            exposure = [set(row["exposed"][key]) for row in rows]
            summary = score(masks, exposure, lengths)
            expectation = sum(Fraction(len(mask) * len(region), n)
                              for mask, region, n in zip(masks, exposure, lengths))
            summary.update(
                exposed=sum(map(len, exposure)), exposed_cores=sum(map(bool, exposure)),
                expected=float(expectation),
            )
            results[key] = summary
        sets.append(dict(group=group, columns=sum(lengths),
                         repeat_columns=sum(map(len, masks)), sides=results))
    primary = sets[0]["sides"]["joint"]
    verdict = "NOTHING"
    if not calibration["qualified"] or primary["underexposed"]:
        verdict = "UNCLEAR"
    elif primary["calls"]:
        verdict = "SIGNAL"
    dump("eye.json", dict(verdict_before_replay=verdict, passages=details, max_sets=sets), start)
    print("Primary joint", primary["total"], "hits on", primary["exposed"],
          "columns, p =", primary["p"], "provisional", verdict)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("setup", "calibrate", "eye"))
    stage = parser.parse_args().stage
    {"setup": setup, "calibrate": calibrate, "eye": evaluate}[stage](perf_counter())
