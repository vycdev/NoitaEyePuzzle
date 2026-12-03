#!/usr/bin/env python3
"""W116's frozen 15-offset test, controls, and per-phase physical receipts."""

import argparse
import hashlib
import json
from collections import Counter, defaultdict
from itertools import chain
from pathlib import Path
from random import Random
import sys
from time import process_time

import graph
import replay


HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
sys.path.insert(0, str(HERE.parent / "W059"))
from scan import load_bodies, parse_atlas


ATLAS = "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
CSV = "data/derived/trigrams.csv"
JSON = "data/derived/messages.json"
OUT = ROOT / "results/work/W116"
LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119, 113)
N = 83
PHASES = tuple(range(15))


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def dump(name, data):
    destination = OUT / name
    with destination.open("x", encoding="utf-8") as handle:
        json.dump(data, handle, separators=(",", ":"), sort_keys=True)
        handle.write("\n")


def components(items, edges):
    neighbors = {item: set() for item in items}
    for a, b in edges:
        neighbors[a].add(b)
        neighbors[b].add(a)
    seen, groups = set(), []
    for root in sorted(items):
        if root in seen:
            continue
        queue, group = [root], []
        seen.add(root)
        while queue:
            node = queue.pop()
            group.append(node)
            for neighbor in sorted(neighbors[node] - seen):
                queue.append(neighbor)
                seen.add(neighbor)
        groups.append(tuple(sorted(group)))
    return tuple(groups)


def geometry(atlas):
    registrations = {}
    covered_by = defaultdict(set)
    for tag, left, right in parse_atlas(atlas):
        for j in range(left.width):
            a = (left.body, left.start + j)
            b = (right.body, right.start + j)
            assert a[1] < LENGTHS[a[0]] and b[1] < LENGTHS[b[0]]
            record = registrations.setdefault(tuple(sorted((a, b))), (a, b, []))
            record[2].append(tag)
            covered_by[a].add(tag)
            covered_by[b].add(tag)
    pairs = tuple(registrations.values())
    with_edges = {tag for _, _, tags in pairs for tag in tags}
    overlap = ((a, b) for tags in covered_by.values() for a in tags for b in tags if a < b)
    atlas_groups = components(with_edges, overlap)
    assert atlas_groups == (tuple(f"P{i:02}" for i in range(1, 6)),
                            tuple(f"P{i:02}" for i in range(6, 19)))
    return pairs, atlas_groups


def clock_for(offset):
    return tuple(tuple(((t + offset) // 5) % 3 for t in range(length)) for length in LENGTHS)


def stepped_for(offset):
    return tuple(replay.stepped_clock(length, offset) for length in LENGTHS)


def edge_table(pairs, bodies, clocks):
    return {i: graph.Edge(i, bodies[a[0]][a[1]], bodies[b[0]][b[1]], b[1] - a[1])
            for i, (a, b, _) in enumerate(pairs) if clocks[a[0]][a[1]] == clocks[b[0]][b[1]]}


def grading(edges, independent, budget, *, attempt_placement):
    assert {e.index: (e.source, e.target, e.delta) for e in edges} == independent
    proof, groups = graph.traverse(edges, N)
    local = graph.union_status(edges, N)
    assert local == (proof["kind"] if proof else "LOCAL_OK")
    support = {
        "physical_pairs": len(edges),
        "glyphs": len({label for e in edges for label in (e.source, e.target)}),
        "signed_equations": len({min((e.source, e.target, e.delta % N),
                                     (e.target, e.source, -e.delta % N)) for e in edges}),
        "label_components": sorted((len(group) for group in groups), reverse=True),
    }
    if proof:
        total = replay.check_certificate(proof, independent)
        assert graph.replay_graph(edges, proof, N) == total
        return {**support, "status": local, "proof": {**proof, "sum": total}}
    if not attempt_placement:
        return {**support, "status": "LOCAL_OK"}
    deadline = process_time() + budget[0]
    result = graph.pack(groups, N, deadline)
    budget[0] = max(0, budget[0] - result["cpu_s"])
    if result["status"] == "UNSAT":
        confirmation = graph.pack(groups, N, process_time() + budget[0], literal=True)
        budget[0] = max(0, budget[0] - confirmation["cpu_s"])
        result["confirmation"] = confirmation["status"]
        if confirmation["status"] != "UNSAT":
            assert confirmation["status"] == "CAP"
            result["status"] = "CAP"
    if result["status"] == "SAT":
        chart = result["coordinates"]
        graph.check_coordinates(edges, chart, N)
        assert all((chart[b] - chart[a] - delta) % N == 0 for a, b, delta in independent.values())
        if len(edges) < 2:
            result["status"] = "SPARSE"
    return {**support, **result}


def evaluate(pairs, groups, regmap, bodies, physical, budget, *, stages):
    results = []
    for offset in PHASES:
        clock, stepped = clock_for(offset), stepped_for(offset)
        table = edge_table(pairs, bodies, clock)
        independent = replay.equation_inputs(pairs, physical, stepped, regmap)
        row = grading(list(table.values()), independent, budget, attempt_placement=True)
        if stages:
            row["components"] = []
            for component in groups:
                subset = [edge for i, edge in table.items() if pairs[i][2][0] in component]
                independent_subset = replay.equation_inputs(pairs, physical, stepped, regmap, component)
                support = grading(subset, independent_subset, budget, attempt_placement=False)
                support["raw_registrations"] = sum(len(pairs[edge.index][2]) for edge in subset)
                support["settings"] = [sum(clock[pairs[e.index][0][0]][pairs[e.index][0][1]] == i
                                           for e in subset) for i in range(3)]
                support["by_passage"] = dict(Counter(tag for e in subset for tag in pairs[e.index][2]))
                row["components"].append(support)
        results.append({"offset": offset, **row})
    return results


def synthetic(pairs, offset):
    rng = Random(f"W116/main/{offset}")

    def shuffled():
        wheel = list(range(N))
        rng.shuffle(wheel)
        return tuple(wheel)

    inner = tuple(shuffled() for _ in range(3))
    shared = shuffled()
    split = (shared, shuffled(), shuffled())
    clock = clock_for(offset)
    all_cells = {(b, t) for b, length in enumerate(LENGTHS) for t in range(length)}
    linked = components(all_cells, ((a, b) for a, b, _ in pairs))
    source = {}

    def emit(point, token):
        b, t = point
        setting = clock[b][t]
        position = (inner[setting][token] + t) % N
        return shared[position], split[setting][position]

    for group in linked:
        current = set(group)
        neighbors = []
        for point in group:
            b, t = point
            for u in (t - 1, t + 1):
                neighbor = (b, u)
                if neighbor in source or neighbor in current and u < t:
                    neighbors.append((point, neighbor))
        allowed = [token for token in range(N)
                   if all(all(a != b for a, b in zip(emit(point, token),
                                                     emit(other, source.get(other, token))))
                          for point, other in neighbors)]
        assert allowed
        choice = rng.choice(allowed)
        source.update(dict.fromkeys(group, choice))
    assert all(source[a] == source[b] for a, b, _ in pairs)
    plain = tuple(tuple(source[b, t] for t in range(length)) for b, length in enumerate(LENGTHS))
    outputs = [tuple(tuple(emit((b, t), token)[arm] for t, token in enumerate(body))
                     for b, body in enumerate(plain)) for arm in (0, 1)]
    for emitted, wheels in zip(outputs, ((shared,) * 3, split)):
        replay.replay_plant(plain, emitted, inner, wheels, offset)
    expected = {glyph: position for position, glyph in enumerate(shared)}
    graph.check_coordinates(list(edge_table(pairs, outputs[0], clock).values()), expected, N)
    return outputs


def controls(pairs, groups, regmap, budget):
    results = []
    for offset in PHASES:
        plant, control = synthetic(pairs, offset)
        row = {"true_offset": offset}
        for name, packet in (("shared", plant), ("split", control)):
            verdicts = evaluate(pairs, groups, regmap, packet, packet, budget, stages=False)
            row[name] = [verdict["status"] for verdict in verdicts]
        assert row["shared"][offset] == "SAT"
        results.append(row)
    return results


def load_geometry():
    raw = (ROOT / ATLAS).read_bytes()
    atlas = raw.decode("utf-8")
    regmap, widths = replay.register(atlas)
    pairs, groups = geometry(atlas)
    assert len(pairs) == len(regmap)
    assert sum(map(len, regmap.values())) == sum(widths.values())
    return raw, pairs, groups, regmap, widths


def load_eye():
    raw = {path: (ROOT / path).read_bytes() for path in (CSV, JSON)}
    bodies = load_bodies(raw[CSV].decode("utf-8"))
    physical = replay.physical_panels(json.loads(raw[JSON])["messages"])
    trimmed = tuple(panel[1:] for panel in physical)
    assert trimmed == bodies and tuple(map(len, bodies)) == LENGTHS
    return raw, bodies, trimmed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eyes"))
    stage = parser.parse_args().stage
    start = process_time()
    atlas, pairs, groups, regmap, widths = load_geometry()
    budget = [600.0]
    if stage == "controls":
        oracles = graph.oracle_suite()
        rows = controls(pairs, groups, regmap, budget)
        result = {"oracles": oracles, "packets": rows}
    else:
        calibration = json.loads((OUT / "controls.json").read_bytes())
        assert calibration["code_sha256"] == hashes()
        assert calibration["atlas_sha256"] == digest(atlas)
        budget[0] = calibration["remaining_placement_cpu_s"]
        raw, bodies, physical = load_eye()
        assert set(chain.from_iterable(bodies)) == set(range(N))
        rows = evaluate(pairs, groups, regmap, bodies, physical, budget, stages=True)
        result = {
            "input_sha256": {path: digest(data) for path, data in raw.items()},
            "body_order": replay.SHORT, "body_lengths": LENGTHS,
            "raw_registrations": sum(widths.values()), "pairs": pairs,
            "atlas_components": groups, "phases": rows,
            "physical_trigrams_replayed": sum(LENGTHS) + len(LENGTHS),
        }
    result.update(atlas_sha256=digest(atlas), code_sha256=hashes(),
                  cpu_s=process_time() - start, remaining_placement_cpu_s=budget[0])
    dump(stage + ".json", result)
    print(f"{stage}: {len(rows)} rows; {process_time() - start:.3f} CPU s")


def hashes():
    return {path.name: digest(path.read_bytes()) for path in
            (HERE / "main.py", HERE / "graph.py", HERE / "replay.py", HERE.parent / "W059" / "scan.py")}


if __name__ == "__main__":
    main()
