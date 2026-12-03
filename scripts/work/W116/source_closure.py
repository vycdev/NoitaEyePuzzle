#!/usr/bin/env python3
"""Close source equality through injective inner substitutions, without chart fitting."""

from collections import Counter, defaultdict, deque
import gzip
from itertools import permutations
import json
from random import Random
from time import process_time

import closure
import graph
import main
import schedules


N = main.N


class SourceClasses:
    def __init__(self, size):
        self.parent = list(range(size))

    def root(self, cell):
        while self.parent[cell] != cell:
            self.parent[cell] = self.parent[self.parent[cell]]
            cell = self.parent[cell]
        return cell

    def join(self, first, second):
        a, b = self.root(first), self.root(second)
        if a == b:
            return False
        self.parent[max(a, b)] = min(a, b)
        return True


def start_classes(size, initial):
    groups = SourceClasses(size)
    for a, b in initial:
        groups.join(a, b)
    return groups


def path_for(edges, start, end):
    if start == end:
        return ()
    adjacency = defaultdict(list)
    for edge in edges:
        adjacency[edge.source].append((edge.target, edge.index, 1))
        adjacency[edge.target].append((edge.source, edge.index, -1))
    queue = deque([start])
    parents = {start: None}
    while queue and end not in parents:
        point = queue.popleft()
        for neighbor, idx, sign in adjacency[point]:
            if neighbor not in parents:
                queue.append(neighbor)
                parents[neighbor] = (point, idx, sign)
    out = []
    while end != start:
        end, idx, sign = parents[end]
        out.append((idx, sign))
    return tuple(reversed(out))


def saturate(times, roles, labels, initial, modulus):
    size = len(times)
    classes = start_classes(size, initial)
    moves = []
    while True:
        by_role = defaultdict(list)
        representative = {}
        for i, stage in enumerate(roles):
            a = representative.setdefault((stage, classes.root(i)), i)
            if a != i:
                by_role[stage].append(graph.Edge(a * size + i, labels[a], labels[i], times[i] - times[a]))
        offsets, groups = {}, {}
        for stage in sorted(set(roles)):
            obstruction, components = graph.traverse(by_role[stage], modulus)
            if obstruction:
                return {"merges": moves, "obstruction": obstruction}
            for component in components:
                root = min(component)
                for label, offset in component.items():
                    offsets[stage, label] = offset
                    groups[stage, label] = root
        found = {}
        merged = False
        for i, (stage, label, tick) in enumerate(zip(roles, labels, times)):
            point = (stage, label)
            signature = (stage, groups.get(point, label), (offsets.get(point, 0) - tick) % modulus)
            j = found.setdefault(signature, i)
            if classes.root(j) == classes.root(i):
                continue
            glyph_path = path_for(by_role[stage], labels[j], label)
            moves.append((j, i, glyph_path))
            assert classes.join(j, i)
            merged = True
        if not merged:
            return {"merges": moves, "obstruction": None}


def physical_replay(times, roles, physical, initial, record, modulus, planted=None):
    size = len(times)
    classes = start_classes(size, initial)
    if planted is not None:
        assert all(planted[a] == planted[b] for a, b in initial)

    def walk(start, terms, expected_stage=None):
        point, value = start, 0
        for arc, sign in terms:
            a, b = divmod(arc, size)
            assert roles[a] == roles[b] and classes.root(a) == classes.root(b)
            if expected_stage is not None:
                assert roles[a] == expected_stage
            else:
                expected_stage = roles[a]
            assert sign in (1, -1)
            if sign < 0:
                a, b = b, a
            assert physical[a] == point
            point, value = physical[b], value + times[b] - times[a]
        return point, value

    for a, b, path in record["merges"]:
        assert roles[a] == roles[b]
        last, total = walk(physical[a], path, roles[a])
        assert last == physical[b] and (total - times[b] + times[a]) % modulus == 0
        if planted is not None:
            assert planted[a] == planted[b]
        assert classes.join(a, b)
    proof = record["obstruction"]
    if proof:
        endpoint, total = walk(proof["start"], proof["steps"])
        assert endpoint == proof["end"]
        if proof["kind"] == "CYCLE":
            assert endpoint == proof["start"] and total % modulus
        else:
            assert proof["kind"] == "COLLISION" and endpoint != proof["start"] and total % modulus == 0


def brute_possible(times, settings, labels, initial, modulus, charts):
    base = start_classes(len(times), initial)
    for left in charts:
        outer = {0: left, 1: None}
        sites_left = {i: (left[labels[i]] - t) % modulus for i, t in enumerate(times) if settings[i] == 0}
        touched = defaultdict(set)
        for i, site in sites_left.items():
            touched[base.root(i)].add(site)
        if any(len(x) > 1 for x in touched.values()):
            continue
        for right in charts:
            sites = {**sites_left, **{i: (right[labels[i]] - t) % modulus
                                     for i, t in enumerate(times) if settings[i] == 1}}
            classes = start_classes(len(times), initial)
            occupants = {}
            for i, setting in enumerate(settings):
                point = setting, sites[i]
                classes.join(i, occupants.setdefault(point, i))
            groups = defaultdict(set)
            for i, setting in enumerate(settings):
                groups[classes.root(i), setting].add(sites[i])
            if all(len(x) == 1 for x in groups.values()):
                return True
    return False


def tiny():
    rng = Random("W116/J/tiny")
    charts = tuple(permutations(range(5)))
    counts = Counter()
    deliberate = (tuple(0 for _ in range(4)), (0, 0, 1, 1), (2, 2, 1, 4), ((0, 2), (1, 3)))
    hard = saturate(*deliberate, 5)
    assert hard["merges"] and hard["obstruction"] and not brute_possible(*deliberate, 5, charts)
    physical_replay(*deliberate, hard, 5)
    for i in range(48):
        width = 6
        times = tuple(rng.randrange(5) for _ in range(width))
        roles = tuple(rng.randrange(2) for _ in times)
        labels = tuple(rng.randrange(5) for _ in times)
        links = tuple((j, rng.randrange(width)) for j in range(i % 7))
        literal = brute_possible(times, roles, labels, links, 5, charts)
        result = saturate(times, roles, labels, links, 5)
        physical_replay(times, roles, labels, links, result, 5)
        assert not (literal and result["obstruction"])
        counts["packets"] += 1
        counts["literal_possible"] += literal
        counts["replayed_obstruction"] += result["obstruction"] is not None
    return {**counts, "cross_setting_fixture": hard}


def controls(pairs, cells, initial):
    results = []
    for i in range(6):
        residues = Random(f"W116/J/schedule/{i}").sample(range(15), 15)
        blocks = tuple(schedules.mask(residues[a:b]) for a, b in ((0, 3), (3, 7), (7, 11), (11, 15)))
        word = schedules.word_from(blocks, 15)
        seed = f"W116/J/plant/{i}"
        _, emitted = schedules.make_plant(pairs, schedules.active_row_clocks(word), seed)
        rng = Random(seed)
        plugs = [rng.sample(range(N), N) for _ in range(4)]
        wheels = [rng.sample(range(N), N) for _ in range(4)]
        roles = tuple(word[t % 15] for _, t in cells)
        times = tuple(t for _, t in cells)
        labels = tuple(emitted[b][t] for b, t in cells)
        plaintext = tuple(plugs[s].index((wheels[s].index(c) - t) % N) for s, c, t in zip(roles, labels, times))
        result = saturate(times, roles, labels, initial, N)
        physical_replay(times, roles, labels, initial, result, N, planted=plaintext)
        assert result["obstruction"] is None
        results.append({"blocks": blocks, "verified_new_source_equalities": len(result["merges"])})
    return results


def read_partitions():
    original = json.loads((main.OUT / "dwell.json").read_bytes())
    details = original["details"]
    if "path" in details:
        assert details["path"] == "generated/work_W116/dwell_detail.json"
        data = (main.ROOT / details["path"]).read_bytes()
        assert len(data) == details["bytes"] and main.digest(data) == details["sha256"]
        details = json.loads(data)
    partitions = sorted(tuple(row["partition"]) for row in details["min_split_partitions"])
    assert len(partitions) == original["partition_counts"]["4"] == 35189 and len(set(partitions)) == len(partitions)
    return partitions, original["input_sha256"]


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    closed, groups = closure.closed_pairs(pairs, regmap)
    direct_points = tuple(sorted({point for a, b, _ in pairs for point in (a, b)}))
    position = {point: i for i, point in enumerate(direct_points)}
    initial = tuple((position[a], position[b]) for a, b, _ in pairs)
    initial_replay = tuple((position[a], position[b]) for a, b in regmap)
    assert sorted(tuple(sorted(ab)) for ab in initial) == sorted(initial_replay)
    times = tuple(t for _, t in direct_points)
    sample = tiny()
    plants = controls(pairs, direct_points, initial)
    partitions, expected_hashes = read_partitions()
    original, bodies, physical = main.load_eye()
    assert expected_hashes == {path: main.digest(data) for path, data in original.items()}
    labels = tuple(bodies[b][t] for b, t in direct_points)
    second_labels = tuple(physical[b][t] for b, t in direct_points)
    deadline = process_time() + 480
    counts = Counter()
    hidden = main.ROOT / "generated/work_W116/source_closure_proofs.jsonl.gz"
    example = None
    with hidden.open("xb") as raw:
        with gzip.GzipFile(filename="", mode="wb", fileobj=raw, mtime=0) as writer:
            for part in partitions:
                if process_time() >= deadline:
                    break
                word = schedules.word_from(part, 15)
                roles = tuple(word[t % 15] for t in times)
                result = saturate(times, roles, labels, initial, N)
                physical_replay(times, roles, second_labels, initial_replay, result, N)
                proof = result["obstruction"]
                status = proof["kind"] if proof else "UNKNOWN"
                counts[status] += 1
                record = {"partition": part, "status": status, **result}
                writer.write(json.dumps(record, separators=(",", ":")).encode("utf-8") + b"\n")
                if proof and example is None:
                    example = record
                if sum(counts.values()) % 5000 == 0:
                    print(f"source closure checked {sum(counts.values())} partitions", flush=True)
    data = hidden.read_bytes()
    result = {"status": "COMPLETE" if sum(counts.values()) == len(partitions) else "CAP",
              "grade_counts": dict(counts), "unrun": len(partitions) - sum(counts.values()), "plants": plants,
              "points": direct_points, "example": example, "tiny": sample, "input_sha256": expected_hashes,
              "atlas_sha256": main.digest(atlas), "code_sha256": main.digest(main.Path(__file__).read_bytes()),
              "receipt": {"path": str(hidden.relative_to(main.ROOT)), "bytes": len(data), "sha256": main.digest(data)},
              "cpu_s": process_time() - start}
    main.dump("source_closure.json", result)
    print(f"source closure: {result['status']}; {dict(counts)}; {result['cpu_s']:.3f} CPU s")


if __name__ == "__main__":
    run()
