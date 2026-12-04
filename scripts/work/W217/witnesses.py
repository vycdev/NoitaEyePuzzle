"""Find reduced coordinate proofs using suffix cells and at most two ring sites."""

import json
import random
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

from order_bound import signed_options
from trial import PREFIX, RESULTS, identity, load_inputs, protocol_hash
from walks import ARMS, BROAD, SIGNS, observations, physical_plan, stream_plan


@dataclass(frozen=True)
class Cell:
    coordinate: tuple
    up: int
    down: int
    lane: int
    rank: int

    def slots(self, side):
        return (self.up, self.down) if side == 0 else (self.down, self.up)


@lru_cache(None)
def allowed_rows(ranks, signs, side, lane, cipher):
    a, b = signs if side == lane else signs[::-1]
    return tuple(sum(1 << j for j, y in enumerate(ranks[1 - side])
                     if (cipher - a * x - b * y) % 83 in BROAD)
                 for x in ranks[side])


def has_choice(maps, options, opposite_size):
    """Intersect the competing center choices at each shared neighbor."""
    whole = ((1 << opposite_size) - 1,) * options
    if len(maps) == 1:
        return any(all(row[x] for row in maps[0].values()) for x in range(options))
    left, right = maps
    grids = [(left.get(other, whole), right.get(other, whole)) for other in left.keys() | right.keys()]
    return any(all(rows_a[x] & rows_b[y] for rows_a, rows_b in grids)
               for x, y in product(range(options), repeat=2))


def combine(cells, ranks, signs, side, centers):
    width = len(ranks[side])
    opposite_size = len(ranks[1 - side])
    initial = ((1 << opposite_size) - 1,) * width
    maps = {center: {} for center in centers}
    for cell in cells:
        center, neighbor = cell.slots(side)
        if center in maps:
            row = allowed_rows(ranks, signs, side, cell.lane, cell.rank)
            existing = maps[center].get(neighbor, initial)
            maps[center][neighbor] = tuple(a & b for a, b in zip(row, existing))
    return tuple(maps.values())


@lru_cache(None)
def allowed_cipher(shift):
    return frozenset((p + shift) % 83 for p in BROAD)


def has_forward_choice(cells, ranks, signs, side, centers):
    constraints = defaultdict(list)
    for cell in cells:
        center, neighbor = cell.slots(side)
        if center in centers:
            constraints[neighbor].append((center, cell))
    for choices in product(ranks[side], repeat=len(centers)):
        names = dict(zip(centers, choices))
        viable = True
        for incident in constraints.values():
            good = False
            for other in ranks[1 - side]:
                for center, cell in incident:
                    own = names[center]
                    if cell.lane != side:
                        shift = signs[0] * other + signs[1] * own
                    else:
                        shift = signs[0] * own + signs[1] * other
                    if cell.rank not in allowed_cipher(shift):
                        break
                else:
                    good = True
                    break
            if not good:
                viable = False
                break
        if viable:
            return True
    return False


def suffix_cells(panels, chart, arm):
    available = {}
    chart_rank = {glyph: rank for rank, glyph in enumerate(chart)}
    for panel_index, panel in enumerate(panels):
        plan = physical_plan(panel, arm)
        assert plan == stream_plan(panel, arm)
        raw = observations(panel.raw, plan, arm.words, arm.schedule.drop_raw, chart_rank)
        offset = int(arm.indicator)
        for position, ((lane, tick, past, rank), (_, _, _, prior)) in enumerate(zip(raw, plan)):
            body_index = position + offset
            if body_index < PREFIX or (prior is not None and prior + offset < PREFIX):
                continue
            coordinate = (panel_index, body_index)
            up, down = (tick, past) if lane == 0 else (past, tick)
            available[coordinate] = Cell(coordinate, up, down, lane, rank)
    return available


@dataclass
class Proof:
    ranks: tuple
    arm: str
    signs: tuple
    side: int
    centers: tuple
    coordinates: tuple
    all_cells: dict

    def relevant(self, coordinate):
        cell = self.all_cells.get(coordinate)
        return cell is not None and cell.slots(self.side)[0] in self.centers

    def compatible(self, coordinates, forward=False):
        cells = [self.all_cells[coord] for coord in coordinates if self.relevant(coord)]
        if forward:
            return has_forward_choice(cells, self.ranks, self.signs, self.side, self.centers)
        maps = combine(cells, self.ranks, self.signs, self.side, self.centers)
        return has_choice(maps, len(self.ranks[self.side]), len(self.ranks[1 - self.side]))


def find_proof(available, ranks, arm, signs):
    winner = None
    for side, word in enumerate(arm.words):
        all_centers = tuple(range(len(word)))
        histogram = [0] * len(word)
        maps = combine(available.values(), ranks, signs, side, all_centers)
        for cell in available.values():
            histogram[cell.slots(side)[0]] += 1
        for size in (1, 2):
            for centers in combinations(all_centers, size):
                priority = (sum(histogram[i] for i in centers), size, side, centers)
                if winner is not None and priority >= winner:
                    continue
                if not has_choice(tuple(maps[i] for i in centers), len(ranks[side]), len(ranks[1 - side])):
                    winner = priority
    if winner is None:
        return None
    _, _, side, centers = winner
    local = [coord for coord, cell in available.items() if cell.slots(side)[0] in centers]
    proof = Proof(ranks, arm.label, signs, side, centers, (), available)
    for coordinate in tuple(local):
        fewer = [coord for coord in local if coord != coordinate]
        if not proof.compatible(fewer):
            local = fewer
    proof.coordinates = tuple(local)
    assert not proof.compatible(local, forward=True)
    for coord in local:
        fewer = [x for x in local if x != coord]
        assert proof.compatible(fewer) and proof.compatible(fewer, forward=True)
    return proof


def minimize_union(proofs, original):
    common = set(original)
    affected = {coordinate: [p for p in proofs if p.relevant(coordinate)] for coordinate in original}
    for coordinate in original:
        common.remove(coordinate)
        if any(proof.compatible(common) for proof in affected[coordinate]):
            common.add(coordinate)
    for proof in proofs:
        assert not proof.compatible(common) and not proof.compatible(common, forward=True)
    for coordinate in sorted(common):
        fewer = common - {coordinate}
        proof = next(p for p in affected[coordinate] if p.compatible(fewer))
        assert proof.compatible(fewer, forward=True)
    return sorted(common)


def controls():
    equal, unequal = (1, 2), (2, 1)
    impossible = ({0: equal, 1: equal}, {0: equal, 1: unequal})
    possible = ({0: equal, 1: equal}, {0: equal, 1: equal})
    assert not has_choice(impossible, 2, 2) and has_choice(possible, 2, 2)
    rng = random.Random(217006)
    for trial in range(96):
        center_count, width, neighbors = 1 + trial % 2, rng.randrange(2, 4), rng.randrange(1, 4)
        maps = tuple({i: tuple(rng.getrandbits(width) for _ in range(width)) for i in range(neighbors)
                      if rng.randrange(3)} for _ in range(center_count))
        whole = (1 << width) - 1
        expected = any(all(maps[j].get(i, (whole,) * width)[choices[j]] & (1 << choices[center_count + i])
                           for j in range(center_count) for i in range(neighbors))
                       for choices in product(range(width), repeat=center_count + neighbors))
        assert expected == has_choice(maps, width, width)


def main():
    start = perf_counter()
    controls()
    panels, chart = load_inputs()
    proofs, unknown = [], []
    for arm in ARMS:
        available = suffix_cells(panels, chart, arm)
        ranks, _ = signed_options(arm.words)
        for signs in SIGNS:
            proof = find_proof(available, ranks, arm, signs)
            if proof is not None:
                proofs.append(proof)
            else:
                unknown.append({"arm": arm.label, "signs": signs})
    original = sorted({coord for proof in proofs for coord in proof.coordinates})
    common = minimize_union(proofs, original)
    ids = {coord: i for i, coord in enumerate(original)}
    coordinates = []
    for panel_index, body_index in original:
        panel = panels[panel_index]
        tri = panel.physical[body_index + 1]
        coordinates.append({"body": panel.name, "cell": body_index, "geometry": tri.coordinates,
                            "row_pair": tri.row_pair, "lane": tri.lane, "rank": chart.index(tri.value)})
    receipt = {"protocol_sha256": protocol_hash(
                   "### Follow-up 6 — Find visible certificates that avoid the shared openings"),
               "files": [identity(Path(__file__))], "control_cases": 96, "unknown": unknown,
               "coordinates": coordinates, "common_cells": [ids[coord] for coord in common],
               "witnesses": [{"arm": proof.arm, "signs": proof.signs, "side": proof.side,
                              "centers": proof.centers, "cells": [ids[coord] for coord in proof.coordinates]}
                             for proof in proofs]}
    target = RESULTS / "witnesses.json"
    target.write_text(json.dumps(receipt, separators=(",", ":")) + "\n")
    sizes = [len(proof.coordinates) for proof in proofs]
    print(json.dumps({"wall_seconds": perf_counter() - start, "proved": len(proofs), "unknown": len(unknown),
                      "individual_witness_range": [min(sizes), max(sizes)] if sizes else [],
                      "union_before": len(original), "union_after": len(common)}))


if __name__ == "__main__":
    main()
