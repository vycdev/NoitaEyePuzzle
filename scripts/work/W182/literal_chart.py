"""Use physical word shifts to reject chart-independent copy constraints."""

import random
import time
from collections import defaultdict

from periodic_copies import residue, sparse_basis
from routes import MENU, N, PLANT_TEXT, encrypt, replay_encrypt, replay_layout
from screen import (
    ATLAS, NOTE, RESULTS, SEED, SYNTHETIC_CHART, body_maps, pin, read_atlas, read_eyes, write_json,
)


def graph_status(records):
    adjacency = defaultdict(list)
    for left, right, delta, _ in records:
        adjacency[left].append((right, delta))
        adjacency[right].append((left, -delta))
    distance = {}
    overlap = False
    for root in sorted(adjacency):
        if root in distance:
            continue
        distance[root] = 0
        observed = {(root[0], 0)}
        visit = [root]
        while visit:
            vertex = visit.pop()
            for other, delta in adjacency[vertex]:
                required = (distance[vertex] + delta) % N
                if other in distance:
                    if distance[other] != required:
                        return "cycle"
                    continue
                overlap |= (other[0], required) in observed
                observed.add((other[0], required))
                distance[other] = required
                visit.append(other)
    return "collision" if overlap else "open"


def algebra_status(records):
    vertices = sorted({vertex for left, right, _, _ in records for vertex in (left, right)})
    indices = {vertex: i for i, vertex in enumerate(vertices)}
    constant = len(vertices)
    relations = []
    for left, right, delta, _ in records:
        coefficients = defaultdict(int)
        coefficients[indices[left]] -= 1
        coefficients[indices[right]] += 1
        coefficients[constant] -= delta
        relations.append({i: value % N for i, value in coefficients.items() if value % N})
    basis = sparse_basis(relations)
    rem, combo = residue({constant: 1}, basis)
    if not rem:
        return "cycle", None, combo
    signatures = {}
    for i, vertex in enumerate(vertices):
        sig = (vertex[0], residue({i: 1}, basis)[0])
        if sig in signatures:
            j = signatures[sig]
            rem, combo = residue({i: 1, j: N - 1}, basis)
            assert not rem
            return "collision", (vertices[i], vertices[j]), combo
        signatures[sig] = i
    return "open", None, {}


def solve(records):
    status, collision, combo = algebra_status(records)
    assert status == graph_status(records)
    cert = None
    if combo:
        coeff = defaultdict(int)
        terms = []
        rhs = 0
        for i, weight in sorted(combo.items()):
            left, right, delta, metadata = records[i]
            coeff[left] -= weight
            coeff[right] += weight
            rhs += weight * delta
            terms.append({"weight": weight, "vertices": [left, right],
                          "delta": delta, "registered": metadata})
        nonzero = {i: value % N for i, value in coeff.items() if value % N}
        if status == "cycle":
            assert not nonzero and rhs % N == N - 1
        else:
            a, b = collision
            assert a != b and a[0] == b[0] and nonzero == {a: 1, b: N - 1} and rhs % N == 0
        cert = {"collision": collision, "constant": rhs % N, "terms": terms}
    return {"status": status, "certificate": cert}


def physical_records(pairs, raw, maps, panel_charts):
    records = []
    for a, i, b, j in sorted(pairs):
        left, right = raw[a][1 + i], raw[b][1 + j]
        shift_a, shift_b = maps[a][i][1], maps[b][j][1]
        left_vertex = (a if panel_charts else "*", left)
        right_vertex = (b if panel_charts else "*", right)
        records.append((left_vertex, right_vertex, (shift_b - shift_a) % N,
                        {"pair": (a, i, b, j), "shifts": [shift_a, shift_b]}))
    return records


def replay_physical(result, raw, physical_maps):
    if result["certificate"] is None:
        return
    for term in result["certificate"]["terms"]:
        a, i, b, j = term["registered"]["pair"]
        shifts = [physical_maps[a][i][1], physical_maps[b][j][1]]
        assert shifts == term["registered"]["shifts"]
        assert term["delta"] == (shifts[1] - shifts[0]) % N
        assert [vertex[1] for vertex in term["vertices"]] == [raw[a][1 + i], raw[b][1 + j]]


def plants():
    toy = [(("*", 0), ("*", 1), 2, None), (("*", 0), ("*", 2), 2, None)]
    assert solve(toy)["status"] == "collision"
    for index, setting in enumerate(MENU):
        rng = random.Random(SEED + 4000 + index)
        shared = rng.sample(SYNTHETIC_CHART, N)
        alternate = rng.sample(SYNTHETIC_CHART, N)
        p, q = range(16, 50), range(21, 55)
        a = PLANT_TEXT[0][:129]
        b = list(PLANT_TEXT[1][:132])
        map_a, map_b = replay_layout(len(a), setting), replay_layout(len(b), setting)
        for i, j in zip(p, q):
            b[map_b[j][0]] = a[map_a[i][0]]
        maps = {"a": map_a, "b": map_b}
        pairs = {("a", i, "b", j) for i, j in zip(p, q)}
        for separate in (False, True):
            target_chart = alternate if separate else shared
            raw = {"a": replay_encrypt(a, 124, shared, setting),
                   "b": replay_encrypt("".join(b), 123, target_chart, setting)}
            assert raw["a"] == encrypt(a, 124, shared, setting)
            assert raw["b"] == encrypt("".join(b), 123, target_chart, setting)
            for i, j in zip(p, q):
                delta = target_chart.index(raw["b"][1 + j]) - shared.index(raw["a"][1 + i])
                assert delta % N == (map_b[j][1] - map_a[i][1]) % N
            records = physical_records(pairs, raw, maps, separate)
            assert solve(records)["status"] == "open"
            if not separate:
                i, j = next((i, j) for i, j in zip(p, q) if map_a[i][1] != map_b[j][1])
                raw["b"][1 + j] = raw["a"][1 + i]
                result = solve(physical_records(pairs, raw, maps, panel_charts=False))
                replay_physical(result, raw, maps)
                assert result["status"] == "cycle"


def main():
    start = time.perf_counter()
    assert "## Follow-up 7 as fixed before running" in NOTE.read_text(encoding="utf-8")
    plants()
    eyes = read_eyes()
    atlas = read_atlas()
    scopes = {name: {(a, i, b, j) for i, j in zip(p, q)} for name, a, p, b, q in atlas}
    scopes["all"] = set.union(*scopes.values())
    report = {}
    for setting in MENU:
        report[setting.label] = {}
        maps, reference = body_maps(eyes, setting)
        for separate in (False, True):
            arm = "panel_charts" if separate else "shared_chart"
            counts = defaultdict(int)
            verdicts = {}
            for label, scope in scopes.items():
                result = solve(physical_records(scope, eyes, maps, separate))
                replay_physical(result, eyes, reference)
                verdicts[label] = result
                if label != "all":
                    counts[result["status"]] += 1
            report[setting.label][arm] = {"row_counts": dict(counts), "scopes": verdicts}
            print(setting.label, arm, dict(counts), "joint", verdicts["all"]["status"])
    write_json(RESULTS / "literal_chart.json", {
        "command": "python3 -B scripts/work/W182/literal_chart.py",
        "input": pin(ATLAS), "shared_positives": len(MENU), "panel_positives": len(MENU),
        "shared_negatives": len(MENU), "settings": report,
        "elapsed_seconds": time.perf_counter() - start,
    })
    print(f"{time.perf_counter() - start:.3f} seconds")


if __name__ == "__main__":
    main()
