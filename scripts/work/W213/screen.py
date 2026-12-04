"""Frozen W213 prefix-compatibility screen, with unlabeled exact cover."""
from argparse import ArgumentParser
from collections import Counter
import hashlib
from itertools import combinations
import json
from pathlib import Path
import random
import sys
import time

import numpy as np
from ortools.sat.python import cp_model

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts"))
from corpus import NAMES, load
from cyclic_pool_pair_bound import independent_certificate

OUT = ROOT / "results/work/W213"
BULK = ROOT / "generated/work_W213"
JSON_PATH = ROOT / "data/derived/messages.json"
CSV_PATH = ROOT / "data/derived/trigrams.csv"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
N = 83
K = 27
SIZE_CAP = 5
CEILINGS = (3, 4)
SEED = 2133
PACKET_CPU = 100
SOLVE_SECONDS = 40
CLOCK = time.process_time


class Capped(Exception):
    pass


def check_time(deadline):
    if CLOCK() >= deadline:
        raise Capped


def dump(path, value):
    with path.open("x", encoding="utf-8") as handle:
        json.dump(value, handle, sort_keys=True, indent=2)
        handle.write("\n")


def signature(bodies):
    return hashlib.sha256(b"\xff".join(bytes(body) for body in bodies)).hexdigest()


def read_eyes():
    messages = load()
    assert tuple(messages) == tuple(NAMES)
    raw = [messages[name]["values"] for name in NAMES]
    bodies = tuple(tuple(body[1:]) for body in raw)
    assert all(body[0] == 66 for body in bodies)
    assert tuple(map(len, bodies)) == LENGTHS
    assert {label for body in bodies for label in body} == set(range(N))
    return bodies


def read_shuffle(bodies, seed, cutoff=0, bins=1):
    """Reject at panel level. Uniform within the stated count strata."""
    rng = random.Random(seed)
    result, attempts = [], []
    for body in bodies:
        end = len(body)
        indices = [cutoff + (end - cutoff) * j // bins for j in range(bins + 1)]
        for attempt in range(1, 10_001):
            trial = list(body[:cutoff])
            for start, stop in zip(indices, indices[1:]):
                region = list(body[start:stop])
                rng.shuffle(region)
                trial.extend(region)
            if all(a != b for a, b in zip(trial, trial[1:])):
                assert Counter(trial) == Counter(body)
                result.append(tuple(trial))
                attempts.append(attempt)
                break
        else:
            raise Capped
    return tuple(result), attempts


def pair_levels(bodies, n):
    """Cumulative zero-initialized counts, reset on each input row."""
    levels = np.zeros((n, n), dtype=np.int16)
    for body in bodies:
        counts = np.zeros((len(body), n), dtype=np.int16)
        counts[np.arange(len(body)), np.asarray(body, dtype=np.intp)] = 1
        counts = np.cumsum(counts, axis=0, dtype=np.int16)
        if len(counts):
            differences = counts[:, :, None] - counts[:, None, :]
            levels = np.maximum(levels, np.max(np.abs(differences), axis=0))
    return levels


def members(mask):
    while mask:
        bit = mask & -mask
        yield bit.bit_length() - 1
        mask ^= bit


def graph(levels, threshold):
    return [
        sum(1 << v for v, level in enumerate(row) if u != v and level <= threshold)
        for u, row in enumerate(levels)
    ]


def cliques(adj, available, size_cap, prefix=()):
    """Increasing member order yields each admissible class once."""
    for vertex in members(available):
        available ^= 1 << vertex
        choice = (*prefix, vertex)
        yield choice
        if size_cap > 1:
            yield from cliques(adj, available & adj[vertex], size_cap - 1, choice)


def component_masks(adj):
    available = (1 << len(adj)) - 1
    while available:
        frontier = available & -available
        connected = frontier
        while frontier:
            neighbors = 0
            for vertex in members(frontier):
                neighbors |= adj[vertex]
            frontier = neighbors & ~connected
            connected |= frontier
        yield connected
        available ^= connected


def clique_exists(adj, candidates, size):
    if size == 1:
        return bool(candidates)
    while candidates.bit_count() >= size:
        bit = candidates & -candidates
        candidates ^= bit
        if clique_exists(adj, candidates & adj[bit.bit_length() - 1], size - 1):
            return True
    return False


def clash_resource(strict_adj, broad_adj, mask, size_cap):
    restricted = {a: set(members(strict_adj[a] & mask)) for a in members(mask)}
    clash = independent_certificate(restricted)
    digits = sum(1 << a for a in clash)
    capacity = min(size_cap, len(clash))
    while not clique_exists(broad_adj, digits, capacity):
        capacity -= 1
    return {"labels": clash, "capacity": capacity}


def bound_table(strict_adj, broad_adj, size_cap, ceiling):
    full = (1 << len(strict_adj)) - 1
    whole = clash_resource(strict_adj, broad_adj, full, size_cap)
    all_components = []
    combined = [0] * (ceiling + 1)
    for component in component_masks(broad_adj):
        witness = (whole if component == full else
                   clash_resource(strict_adj, broad_adj, component, size_cap))
        labels = list(members(component))
        base = (len(labels) + size_cap - 1) // size_cap
        if any((component ^ (1 << a)) & ~broad_adj[a] for a in labels):
            base = max(base, 2)
        costs = [max(base, len(witness["labels"]) - e * (witness["capacity"] - 1))
                 for e in range(ceiling + 1)]
        combined = [min(combined[e - used] + costs[used] for used in range(e + 1))
                    for e in range(ceiling + 1)]
        all_components.append({"labels": labels, "witness": witness, "size_or_split_floor": base})
    whole_floors = [len(whole["labels"]) - e * (whole["capacity"] - 1)
                    for e in range(ceiling + 1)]
    return {"whole": whole, "components": all_components,
            "class_floors": [max(a, b) for a, b in zip(combined, whole_floors)]}


def solve(strict_adj, broad_adj, classes, ceiling, size_cap, deadline, witness=None,
          solve_seconds=SOLVE_SECONDS, max_class_size_count=None):
    """Use column variables for strict classes and ordered, unlabeled relaxed slots."""
    start = CLOCK()
    wall = time.perf_counter()
    model = cp_model.CpModel()
    n = len(strict_adj)
    all_labels = (1 << n) - 1
    incident = [[] for _ in range(n)]
    strict_vars = []
    maximum_size_vars = []
    for i, block in enumerate(cliques(strict_adj, all_labels, size_cap)):
        if i % 1024 == 0:
            check_time(deadline)
        use = model.new_bool_var(f"strict_{i}")
        strict_vars.append((block, use))
        for vertex in block:
            incident[vertex].append(use)
        if len(block) == size_cap:
            maximum_size_vars.append(use)

    relaxed = []
    occupied = []
    bad_pairs = [(a, b) for a, b in combinations(range(n), 2) if not (broad_adj[a] >> b & 1)]
    for slot in range(ceiling):
        check_time(deadline)
        choices = [model.new_bool_var(f"r{slot}_{v}") for v in range(n)]
        used = model.new_bool_var(f"used_{slot}")
        occupied.append(used)
        model.add(sum(choices) >= used)
        model.add(sum(choices) <= size_cap * used)
        if witness:
            model.add(sum(choices[v] for v in witness["labels"]) <= witness["capacity"])
        if max_class_size_count is not None:
            at_max = model.new_bool_var(f"max_size_{slot}")
            model.add(sum(choices) == size_cap).only_enforce_if(at_max)
            model.add(sum(choices) <= size_cap - 1).only_enforce_if(at_max.Not())
            maximum_size_vars.append(at_max)
        for a, b in bad_pairs:
            model.add_at_most_one(choices[a], choices[b])
        if relaxed:
            previous = relaxed[-1]
            for v, selector in enumerate(choices):
                model.add_bool_or(previous[:v]).only_enforce_if(selector)
        relaxed.append(choices)
        for v, selector in enumerate(choices):
            incident[v].append(selector)

    for slots in incident:
        model.add_exactly_one(slots)
    model.add(sum(use for _, use in strict_vars) + sum(occupied) == classes)
    if max_class_size_count is not None:
        model.add(sum(maximum_size_vars) <= max_class_size_count)

    check_time(deadline)
    solver = cp_model.CpSolver()
    solver.parameters.num_search_workers = 1
    solver.parameters.random_seed = SEED
    solver.parameters.max_time_in_seconds = min(solve_seconds, deadline - CLOCK())
    status = solver.solve(model)
    if status == cp_model.MODEL_INVALID:
        raise RuntimeError(solver.response_stats())
    answer = []
    if status in (cp_model.OPTIMAL, cp_model.FEASIBLE):
        answer += [list(block) for block, use in strict_vars if solver.value(use)]
        answer += [[v for v, x in enumerate(slot) if solver.value(x)]
                   for slot, used in zip(relaxed, occupied) if solver.value(used)]
        assert len(answer) == classes and sorted(sum(answer, [])) == list(range(n))
    return {"solver_status": solver.status_name(status), "partition": sorted(answer),
            "strict_columns": len(strict_vars), "variables": len(model.proto.variables),
            "constraints": len(model.proto.constraints), "branches": solver.num_branches,
            "conflicts": solver.num_conflicts, "cpu_seconds": CLOCK() - start,
            "wall_seconds": time.perf_counter() - wall,
            "solver_limit_seconds": solver.parameters.max_time_in_seconds}


def solve_packet(bodies, n=N, classes=K, size_cap=SIZE_CAP, ceilings=CEILINGS, cpu=PACKET_CPU):
    start, wall = CLOCK(), time.perf_counter()
    deadline = start + cpu
    levels = pair_levels(bodies, n)
    strict = graph(levels, 1)
    broad = graph(levels, 2)
    bounds = bound_table(strict, broad, size_cap, max(ceilings))
    decisions = {}
    for ceiling in ceilings:
        try:
            row = solve(strict, broad, classes, ceiling, size_cap, deadline, bounds["whole"])
        except Capped:
            row = {"solver_status": "UNKNOWN", "partition": [], "capped_during": "model_build"}
        partition = row["partition"]
        if partition:
            observed = sorted(max((int(levels[a, b]) for a, b in combinations(block, 2)),
                                  default=0) for block in partition)
            assert observed[-1] <= 2 and observed.count(2) <= ceiling
            row["partition_maxima_counts"] = dict(sorted(Counter(observed).items()))
        row["bound_refutes"] = bounds["class_floors"][ceiling] > classes
        assert not row["bound_refutes"] or not partition
        decisions[str(ceiling)] = row
    return {"body_signature": signature(bodies), "bounds": bounds, "class_count": classes,
            "label_count": n, "size_cap": size_cap, "decisions": decisions,
            "pair_level_counts": dict(sorted(Counter(int(levels[a, b])
                                                     for a, b in combinations(range(n), 2)).items())),
            "strict_edges": sum(mask.bit_count() for mask in strict) // 2,
            "relaxed_edges": sum(mask.bit_count() for mask in broad) // 2,
            "cpu_seconds": CLOCK() - start, "wall_seconds": time.perf_counter() - wall}


def main():
    parser = ArgumentParser()
    parser.add_argument("--utc", required=True, help="UTC from date -u")
    args = parser.parse_args()
    qualification = json.loads((OUT / "qualification.json").read_text())
    assert qualification["qualified"]
    eyes = read_eyes()
    manifest = {"utc": args.utc, "eyes": "packet_eye.json", "packets": [],
                "input_hashes": {str(path.relative_to(ROOT)): hashlib.sha256(path.read_bytes()).hexdigest()
                                 for path in (JSON_PATH, CSV_PATH)},
                "lengths": LENGTHS, "cells": CEILINGS, "packet_cpu_cap": PACKET_CPU}
    for seed in [None, *range(2133000, 2133016)]:
        path = OUT / ("packet_eye.json" if seed is None else f"packet_{seed}.json")
        if seed is None:
            bodies, attempts = eyes, None
        else:
            bodies, attempts = read_shuffle(eyes, seed)
        result = solve_packet(bodies)
        result.update({"utc": args.utc, "seed": seed, "shuffle_attempts": attempts})
        dump(path, result)
        manifest["packets"].append(path.name)
        print(path.name, result["strict_edges"], result["relaxed_edges"],
              result["bounds"]["class_floors"],
              {key: value["solver_status"] for key, value in result["decisions"].items()},
              round(result["cpu_seconds"], 3), flush=True)
    dump(OUT / "panel.json", manifest)


if __name__ == "__main__":
    main()
