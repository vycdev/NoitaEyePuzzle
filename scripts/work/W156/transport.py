"""Certify short-cycle and noncommutation obstructions in projected copy maps."""

import json
import time
from collections import Counter
from itertools import combinations, permutations

import trial
import projective
import replay


CLASS_OK = {"identity", "paths", "full_cycle"}


def graph_check(edges, size):
    successors, predecessors = {}, {}
    for left, right in edges:
        if left in successors and successors[left] != right:
            return "forward_conflict", [(left, successors[left]), (left, right)]
        if right in predecessors and predecessors[right] != left:
            return "inverse_conflict", [(predecessors[right], right), (left, right)]
        successors[left] = right
        predecessors[right] = left
    loop = next(((x, y) for x, y in edges if x == y), None)
    moved = next(((x, y) for x, y in edges if x != y), None)
    if loop is not None:
        if moved is not None:
            return "fixed_and_moved", [loop, moved]
        return "identity", []

    cycles = []
    checked = set()
    for start in successors:
        chain = {}
        current = start
        while current in successors and current not in checked and current not in chain:
            chain[current] = len(chain)
            current = successors[current]
        if current in chain:
            cycle = list(chain)[chain[current]:]
            cycles.append([(x, successors[x]) for x in cycle])
        checked.update(chain)
    if cycles:
        shortest = min(cycles, key=lambda edges: (len(edges), edges))
        if len(shortest) == size:
            return "full_cycle", []
        return "short_cycle", shortest
    return "paths", []


def independent_ok(edges, size):
    edges = set(edges)
    left = {a for a, _ in edges}
    right = {b for _, b in edges}
    if len(left) != len(edges) or len(right) != len(edges):
        return False
    fixed_points = left & {a for a, b in edges if a == b}
    if fixed_points:
        return len(fixed_points) == len(edges)
    # Peel all paths from their ends. The remainder is the union of cycles.
    while edges:
        left = {a for a, _ in edges}
        right = {b for _, b in edges}
        peeled = {(a, b) for a, b in edges if a in right and b in left}
        if peeled == edges:
            if len(peeled) != size:
                return False
            point = min(left)
            relation = dict(peeled)
            visited = {point}
            point = relation[point]
            while point not in visited:
                visited.add(point)
                point = relation[point]
            return len(visited) == size
        edges = peeled
    return True


def verify_certificate(category, witness, edges, size):
    assert set(witness) <= set(edges)
    if category in CLASS_OK:
        assert not witness
    elif category == "short_cycle":
        assert 2 <= len(witness) < size
        assert len({a for a, _ in witness}) == len(witness)
        assert [b for _, b in witness] == [a for a, _ in witness[1:] + witness[:1]]
    else:
        (a, b), (c, d) = witness
        assert {
            "forward_conflict": a == c and b != d,
            "inverse_conflict": a != c and b == d,
            "fixed_and_moved": a == b and c != d,
        }[category]


def commute(first, second):
    a = {start: end for start, end in first}
    b = {start: end for start, end in second}
    witnesses = []
    for start in sorted(a.keys() & b.keys()):
        mid_a, mid_b = a[start], b[start]
        if mid_a in b and mid_b in a and b[mid_a] != a[mid_b]:
            witnesses.append((start, mid_a, b[mid_a], mid_b, a[mid_b]))
    return witnesses


def audit_commute(first, second, witnesses):
    ab = {start: end for start, mid in first for relay, end in second if mid == relay}
    ba = {start: end for start, mid in second for relay, end in first if mid == relay}
    assert {start for start in ab.keys() & ba.keys() if ab[start] != ba[start]} == {
        start for start, _, _, _, _ in witnesses
    }


def tiny_controls():
    cases = {}
    for size in (3, 5):
        identity = set((a, a) for a in range(size))
        complete = [identity]
        for tail in permutations(range(1, size)):
            cycle = (0,) + tail
            complete.append(set(zip(cycle, cycle[1:] + cycle[:1])))
        checked = 0
        for width in range(size + 1):
            for domains in combinations(range(size), width):
                for images in permutations(range(size), width):
                    partial = list(zip(domains, images))
                    kind, cert = graph_check(partial, size)
                    expected = any(set(partial) <= extension for extension in complete)
                    assert expected == independent_ok(partial, size) == (kind in CLASS_OK)
                    verify_certificate(kind, cert, partial, size)
                    checked += 1
        cases[size] = checked
    first = [(point, (point + 1) % 5) for point in range(5)]
    second = [(point, (point + 2) % 5) for point in range(5)]
    contrast = [(0, 1), (1, 3), (3, 2), (2, 4), (4, 0)]
    assert graph_check(contrast, 5)[0] == "full_cycle"
    assert not commute(first, second)
    cert = commute(first, contrast)
    assert cert
    audit_commute(first, second, [])
    audit_commute(first, contrast, cert)
    return {"partial_injections": cases, "tiny_commutation_pairs": 2}


def project_maps(ranks, audit_ranks, windows, origin, directions):
    row_cells = []
    for id_, left, a, right, b, width in windows:
        if (b - a) % 2:
            continue
        primary = projective.source_pairs(ranks, left, a, right, b, width, origin)
        audit = projective.independent_pairs(audit_ranks, left, a, right, b, width, origin)
        assert primary == audit
        row_cells.append((id_, (left, right), primary))
    available = {}
    for lane in range(2):
        for direction in directions:
            local = []
            for id_, bodies, cells in row_cells:
                positions = {}
                for position_left, position_right, first, second in cells[lane]:
                    edge = projective.project(first, direction), projective.project(second, direction)
                    positions.setdefault(edge, [position_left, position_right])
                kind, witness = graph_check(list(positions), 83)
                assert independent_ok(positions, 83) == (kind in CLASS_OK)
                verify_certificate(kind, witness, positions, 83)
                local.append({"id": id_, "bodies": bodies, "kind": kind, "positions": positions,
                              "certificate": [[edge, positions[edge]] for edge in witness]})
            noncommuting = []
            checked = 0
            for first, second in combinations((row for row in local if row["kind"] in CLASS_OK), 2):
                ab, ba = first["positions"], second["positions"]
                outcomes = commute(ab, ba)
                audit_commute(ab, ba, outcomes)
                checked += 1
                if outcomes:
                    vertex, mid_a, end_a, mid_b, end_b = outcomes[0]
                    noncommuting.append({
                        "windows": (first["id"], second["id"]),
                        "first_map_then_second": [vertex, mid_a, end_a],
                        "second_map_then_first": [vertex, mid_b, end_b],
                        "first_window_positions": [ab[vertex, mid_a], ab[mid_b, end_b]],
                        "second_window_positions": [ba[mid_a, end_a], ba[vertex, mid_b]],
                    })
            available[lane, direction] = {"local": local, "commutation_checked": checked,
                                          "noncommuting": noncommuting}
    return available


def pass_local(row):
    return all(window["kind"] in CLASS_OK for window in row["local"])


def compact(row):
    return {
        "local": [{key: value for key, value in window.items() if key != "positions"}
                  for window in row["local"]],
        "commutation_checked": row["commutation_checked"],
        "noncommuting": row["noncommuting"],
    }


def main():
    started = trial.utc()
    timer = time.perf_counter()
    small = tiny_controls()
    windows = trial.read_atlas()
    projected = json.loads((trial.RESULTS / "projective.json").read_text(encoding="utf-8"))
    plants = []
    for record in projected["plants"]:
        origin, slope, directions = record["origin"], record["slope"], record["supplied_directions"]
        coded = projective.build_plant(record["seed"], windows, origin, slope, record["matrix"])
        plant_maps = project_maps(coded, coded, windows, origin, sorted(set(directions)))
        supplied = [plant_maps[lane, direction] for lane, direction in enumerate(directions)]
        assert all(pass_local(row) and not row["noncommuting"] for row in supplied)
        plants.append({"seed": record["seed"], "local_maps": sum(len(row["local"]) for row in supplied),
                       "commutations": sum(row["commutation_checked"] for row in supplied)})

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
    results = []
    for hypothesis in projected["eye"]:
        origin = hypothesis["origin"]
        maps = project_maps(ranks, audit_ranks, windows, origin, range(84))
        local = []
        for slope, slope_result in hypothesis["slopes"].items():
            for axes in slope_result["survivors"]:
                directions = [maps[lane, d] for lane, d in enumerate(axes)]
                local.append({
                    "slope": int(slope), "directions": axes,
                    "passes_local": all(pass_local(row) for row in directions),
                    "passes_commutation": all(not row["noncommuting"] for row in directions),
                    "details": [compact(row) for row in directions],
                })
        results.append({
            "origin": origin,
            "local_counts": Counter(window["kind"] for row in maps.values() for window in row["local"]),
            "commutation_checks": sum(row["commutation_checked"] for row in maps.values()),
            "noncommuting_checks": sum(len(row["noncommuting"]) for row in maps.values()),
            "projective_survivors": local,
        })
    receipt = {
        "started_utc": started, "complete_utc": trial.utc(),
        "runtime_seconds": time.perf_counter() - timer,
        "command": "python3 -B scripts/work/W156/transport.py",
        "tiny_controls": small, "plants": plants, "eye": results,
    }
    trial.save_json(trial.RESULTS / "transport.json", receipt)
    print(json.dumps({key: value for key, value in receipt.items() if key != "eye"}, indent=2))
    for result in results:
        print(json.dumps({
            "origin": result["origin"],
            "local_counts": result["local_counts"],
            "commutation_checks": result["commutation_checks"],
            "noncommuting_checks": result["noncommuting_checks"],
            "survivors": [
                {key: value for key, value in row.items() if key != "details"}
                for row in result["projective_survivors"]
            ],
        }))


if __name__ == "__main__":
    main()
