"""Bound edited atlas copies by distinct physical cells."""

import json
import random
import runpy
import time
from collections import Counter
from itertools import combinations, product

import copy_constraints as copy
import model
import trial


SEED = trial.SEED + 8_000_000
LIMIT = 3
CAP_SECONDS = 900


class Physical:
    def __init__(self, points):
        self.points = points
        self.cells = tuple(sorted({cell for a, t, b, u in points for cell in ((a, t), (b, u))}))
        index = {cell: i for i, cell in enumerate(self.cells)}
        self.edges = tuple((index[a, t], index[b, u]) for a, t, b, u in points)
        incident = [0] * len(self.cells)
        for i, (left, right) in enumerate(self.edges):
            incident[left] |= 1 << i
            incident[right] |= 1 << i
        self.incident = tuple(incident)

    def mask(self, selected):
        value = 0
        for cell in selected:
            value |= self.incident[cell]
        return value

    def endpoints(self, witness):
        return sorted({cell for i in witness for cell in self.edges[i]})

    def audit(self):
        for i, cell in enumerate(self.cells):
            expect = tuple(j for j, (a, t, b, u) in enumerate(self.points) if cell in ((a, t), (b, u)))
            assert copy.proof_ids(self.incident[i]) == expect


def active(rows, removed):
    return tuple((i, row) for i, row in rows if not (removed & (1 << i)))


def packing(rows, physical, modulus):
    removed = 0
    witnesses = []
    while True:
        retained = active(rows, removed)
        grade, proof = copy.verified(retained, modulus)
        if grade == "compatible":
            break
        endpoints = physical.endpoints(proof)
        assert all(not removed & (1 << i) for i in proof)
        packed = tuple(physical.cells[i] for i in endpoints)
        assert all(set(packed).isdisjoint(x) for x in witnesses)
        witnesses.append(packed)
        removed |= physical.mask(endpoints)
    return witnesses


def bounded(rows, physical, modulus):
    class Capped(Exception):
        pass

    cache = {}
    dead = {}

    def witness(deleted):
        if deleted in cache:
            return cache[deleted]
        if len(cache) >= copy.BRANCH_CAP:
            raise Capped
        retained = active(rows, deleted)
        identical = {}
        proof = ()
        for i, (a, b, pa, pb, delta) in retained:
            signature = (a, b, pa, pb) if a != b else (-1, -1, pa, pb)
            if signature in identical:
                previous_i, previous_delta = identical[signature]
                if delta != previous_delta:
                    proof = (previous_i, i)
                    break
            else:
                identical[signature] = (i, delta)
        if proof:
            assert copy.forest(tuple((i, rows[i][1]) for i in proof), modulus) == "inconsistent"
        else:
            _, proof = copy.verified(retained, modulus)
        if proof:
            implicated = [(i, rows[i][1]) for i in proof]
            for index in reversed(proof):
                subset = [(i, row) for i, row in implicated if i != index]
                if copy.forest(subset, modulus) != "compatible":
                    implicated = subset
            proof = tuple(i for i, _ in implicated)
            assert proof
        cache[deleted] = physical.endpoints(proof)
        return cache[deleted]

    def search(deleted, remaining):
        if dead.get(deleted, -1) >= remaining:
            return False
        endpoints = witness(deleted)
        if not endpoints:
            return True
        if remaining:
            prioritized = sorted(endpoints, key=lambda i: (-bin(physical.incident[i] & ~deleted).count("1"), i))
            for cell in prioritized:
                mask = deleted | physical.incident[cell]
                assert mask != deleted
                if search(mask, remaining - 1):
                    return True
        dead[deleted] = remaining
        return False

    try:
        for depth in range(LIMIT + 1):
            if search(0, depth):
                return depth, len(cache)
    except Capped:
        return "capped", len(cache)
    return "rejected", len(cache)


def direct(rows, physical, modulus):
    for depth in range(LIMIT + 1):
        for subset in combinations(physical.cells, depth):
            kept = tuple((i, row) for i, row in rows
                         if all(cell not in subset for cell in (
                             (physical.points[i][0], physical.points[i][1]),
                             (physical.points[i][2], physical.points[i][3]),
                         )))
            if copy.forest(kept, modulus) == "compatible":
                return depth
    return "rejected"


def tiny(rng):
    checks = Counter()
    for _ in range(96):
        modulus = 5
        points = tuple(sorted(rng.sample([(0, t, 1, u) for t, u in product(range(4), repeat=2)],
                                        rng.randrange(3, 15))))
        labels = [[rng.randrange(modulus) for _ in range(4)] for _ in range(2)]
        rows = tuple(enumerate(
            copy.Equation(labels[a][t], labels[b][u], a, b, rng.randrange(modulus))
            for a, t, b, u in points
        ))
        geometry = Physical(points)
        geometry.audit()
        bound = packing(rows, geometry, modulus)
        expected = direct(rows, geometry, modulus)
        actual, _ = bounded(rows, geometry, modulus)
        assert expected == actual
        assert actual == "rejected" or len(bound) <= actual
        checks[str(actual)] += 1
    return dict(checks)


def full_controls(rows, rng):
    points = copy.ordered_rows(rows)
    physical = Physical(points)
    results = []
    for steps, edits in product(model.STEPS, range(LIMIT + 1)):
        text = copy.shared_labels(rows, rng)
        wheel = rng.sample(range(model.MODULUS), model.MODULUS)
        phases = {i: rng.randrange(len(steps)) for i in range(len(model.NAMES))}
        resets = [rng.randrange(model.MODULUS) for _ in model.NAMES]
        packet = []
        for i, plaintext in enumerate(text):
            clock = model.rotations(steps, len(plaintext), phases[i])
            packet.append([wheel[(p + offset + resets[i]) % model.MODULUS] for p, offset in zip(plaintext, clock)])
        edited = rng.sample(range(len(physical.cells)), edits)
        for position in edited:
            p, t = physical.cells[position]
            packet[p][t] = (packet[p][t] + 1) % model.MODULUS
        original_eqs = copy.phase_rows(points, packet, steps, phases)
        assert copy.forest(active(original_eqs, physical.mask(edited)), model.MODULUS) == "compatible"
        actual, _ = bounded(original_eqs, physical, model.MODULUS)
        assert isinstance(actual, int) and actual <= edits, (steps, edits, actual)
        results.append({"steps": steps, "injected": edits, "accepted_after": actual})
    return results


def check_group(component, packet, steps, began):
    points = copy.ordered_rows(component)
    physical = Physical(points)
    physical.audit()
    panels = copy.panels_of(points)
    possible = len(steps) ** len(panels)
    packing_counts, outcomes = Counter(), Counter()
    branches = 0
    example = None
    for phases in product(range(len(steps)), repeat=len(panels)):
        if time.perf_counter() - began > CAP_SECONDS:
            break
        rows = copy.phase_rows(points, packet, steps, dict(zip(panels, phases)))
        packed = packing(rows, physical, model.MODULUS)
        if example is None:
            example = packed
        packing_counts[str(len(packed))] += 1
        if len(packed) > LIMIT:
            outcomes["packed_rejection"] += 1
            continue
        status, visited = bounded(rows, physical, model.MODULUS)
        branches += visited
        outcomes[str(status)] += 1
    return {
        "steps": steps,
        "panels": tuple(model.NAMES[i] for i in panels),
        "registrations": [tag for tag, _ in component],
        "equations": len(points),
        "physical_cells": len(physical.cells),
        "possible_phase_cases": possible,
        "completed_phase_cases": sum(outcomes.values()),
        "packing_witness_counts": dict(packing_counts),
        "up_to_three_edits": dict(outcomes),
        "deletion_states": branches,
        "example_zero_phase_packed_cells": [
            [(model.NAMES[p], t) for p, t in witness] for witness in example or ()
        ],
    }


def main():
    utc = trial.utc()
    began = time.perf_counter()
    w129 = runpy.run_path(str(model.ROOT / "scripts/work/W129/phase.py"))
    registrations = w129["atlas_rows"]()
    components = copy.component_rows(registrations)
    rng = random.Random(SEED)
    tiny_outcomes = tiny(rng)
    supplied = full_controls(registrations, rng)
    packet, _, _ = model.read_eye()
    results = []
    for steps, component in product(model.STEPS, components):
        results.append(check_group(component, packet, steps, began))
        record = results[-1]
        print(record["steps"], record["panels"], record["up_to_three_edits"], flush=True)
    receipt = {
        "utc_start": utc,
        "utc_end": trial.utc(),
        "elapsed_seconds": time.perf_counter() - began,
        "untimed_phase_branch_limit": copy.BRANCH_CAP,
        "elapsed_budget_seconds": CAP_SECONDS,
        "seed": SEED,
        "tiny": tiny_outcomes,
        "supplied": supplied,
        "cases": results,
    }
    print(json.dumps(model.write_json(model.RESULTS / "copy_cell_edits.json", receipt)))


if __name__ == "__main__":
    main()
