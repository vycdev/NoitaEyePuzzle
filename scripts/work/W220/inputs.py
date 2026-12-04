"""Registered inputs and fresh overlap plants for the bounded repair test."""

import csv
from collections import Counter
import hashlib
from pathlib import Path
import random
import sys

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
RESULTS = ROOT / "results/work/W220"
GENERATED = ROOT / "generated/work_W220"
IDS = (8, 10, 14, 17)
P = 83
TINY_SEED = 202612042205
PLANT_SEED = 202612042283
WINDOWS = (
    (8, "east4", 71, "west4", 74, 26),
    (10, "east4", 60, "east5", 61, 25),
    (14, "west4", 71, "east5", 69, 25),
    (17, "west4", 37, "east5", 36, 25),
)
sys.path.extend(str(HERE.parent / name) for name in ("W005", "W063"))
from monic_blocks import load_bodies
from panel_overlap import place_plant, positions, triangles, audit_triangle


def input_csv():
    stored = {}
    path = ROOT / "data/derived/trigrams.csv"
    with path.open(newline="") as stream:
        for record in csv.DictReader(stream):
            digits = record["digits_base5"]
            value = int(record["value"])
            assert len(digits) == 3 and value == int(digits, 5)
            key = record["message"], int(record["index"])
            assert key not in stored
            stored[key] = value
    assert len(set(stored.values())) == 83
    result = {
        passage: tuple((stored[src, lo + tick + 1], stored[dst, hi + tick + 1])
                       for tick in range(length))
        for passage, src, lo, dst, hi, length in WINDOWS
    }
    return result, hashlib.sha256(path.read_bytes()).hexdigest()


def input_json():
    bodies, ranks, details = load_bodies()
    chart = details["chart_in_rank_order"]
    assert chart == list(range(83)) and ranks == dict(enumerate(chart))
    return {
        passage: tuple(zip(bodies[src][lo:lo + length], bodies[dst][hi:hi + length]))
        for passage, src, lo, dst, hi, length in WINDOWS
    }, details["sha256"]


class Packet:
    def __init__(self, p, physical):
        assert tuple(physical) == IDS
        self.p = p
        self.physical = physical
        offsets = {}
        for passage, rows in physical.items():
            for i, (x, y) in enumerate(rows):
                offsets.setdefault((passage, x, y), []).append(i)
        self.types = tuple(sorted(offsets))
        self.offsets = tuple(offsets[arrow] for arrow in self.types)
        self.by_arrow = {arrow: i for i, arrow in enumerate(self.types)}
        self.boundary = {
            i for i, (passage, _, _) in enumerate(self.types)
            if all(off < 2 or off >= len(physical[passage]) - 2 for off in self.offsets[i])
        }


def tiny_packets():
    rng = random.Random(TINY_SEED)
    for index in range(64):
        chart = rng.sample(range(5), 5)
        inverse = {x: j for j, x in enumerate(chart)}
        rows = {}
        for map_id in IDS:
            a, b = rng.randrange(1, 5), rng.randrange(5)
            action = [inverse[(a * x + b) % 5] for x in chart]
            if 32 <= index < 48:
                action = rng.sample(range(5), 5)
            take = rng.randrange(0, 3) if index >= 48 else rng.randrange(1, 5)
            row = [(x, action[x]) for x in rng.sample(range(5), take)]
            if 16 <= index < 32 and rng.randrange(2):
                k = rng.randrange(take)
                x, y = row[k]
                row[k] = (x, (y + rng.randrange(1, 5)) % 5)
            if index >= 48 and row and rng.randrange(3) == 0:
                x, y = rng.choice(row)
                row.extend(((x, y), (x, (y + rng.randrange(1, 5)) % 5)))
            rows[map_id] = tuple(row)
        yield Packet(5, rows)


def compose(after, before):
    a, b = after
    c, d = before
    return a * c % P, (a * d + b) % P


def overlap_plant(rng):
    windows = positions()
    chart = rng.sample(range(P), P)
    inverse = {x: label for label, x in enumerate(chart)}
    params = {i: (rng.randrange(1, P), rng.randrange(P)) for i in (8, 14, 17)}
    params[10] = compose(params[14], params[8])
    maps = tuple(tuple(inverse[(params[i][0] * x + params[i][1]) % P] for x in chart)
                 for i in IDS)
    placed, components = place_plant(windows, maps, rng)
    physical = {i: tuple((placed[src], placed[dst]) for src, dst in w)
                for i, w in zip(IDS, windows)}
    assert audit_triangle(tuple(physical.values()), triangles(windows), windows) == placed
    return physical, {"chart": chart, "params": params}, placed, components


def f83_packets():
    rng = random.Random(PLANT_SEED)
    overlap_start = tuple(start for start, _, _ in triangles(positions()))
    for index in range(12):
        number, multiplicity = 1 + index // 6, 1 + (index // 3) % 2
        replace = index % 2 == 0
        for draws in range(1, 513):
            clean, witness, placed, components = overlap_plant(rng)
            triangle_sources = {placed[start] for start in overlap_start}
            counts = Counter(clean[10])
            choices = sorted((x, y) for (x, y), count in counts.items()
                             if x in triangle_sources and count == multiplicity)
            if len(choices) >= number:
                break
        else:
            raise RuntimeError("no supplied packet with eligible injection sites")
        selections = rng.sample(choices, number)
        used_targets = {y for _, y in clean[10]}
        new_targets = rng.sample(sorted(set(range(P)) - used_targets), number)
        altered = dict(zip(selections, new_targets))
        injections = {(10, x, altered[x, y]) for x, y in altered}
        corrupt = clean.copy()
        if replace:
            corrupt[10] = tuple((x, altered.get((x, y), y)) for x, y in clean[10])
        else:
            corrupt[10] += tuple((x, y) for _, x, y in sorted(injections)
                                 for _ in range(multiplicity))
        yield (
            Packet(P, clean), Packet(P, corrupt), witness, injections,
            {"index": index, "draws": draws, "components": components,
             "types_injected": number, "multiplicity": multiplicity, "replaced": replace},
        )
