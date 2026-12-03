#!/usr/bin/env python3
"""Close physical copy paths before testing the fixed clock constraints."""

from collections import Counter, defaultdict, deque
from itertools import combinations
import json
from random import Random
from time import process_time

import graph
import main
import replay
import schedules


PERIOD = schedules.PERIOD
N = main.N


def physical_classes(regmap):
    parent = {}

    def root(cell):
        while cell != parent[cell]:
            cell = parent[cell]
        return cell

    for a, b in regmap:
        parent.setdefault(a, a)
        parent.setdefault(b, b)
        parent[root(b)] = root(a)
    groups = defaultdict(list)
    for cell in sorted(parent):
        groups[root(cell)].append(cell)
    return sorted(map(tuple, groups.values()))


def closed_pairs(pairs, regmap):
    adjacency = defaultdict(dict)
    for i, (a, b, _) in enumerate(pairs):
        adjacency[a][b] = (i, 1)
        adjacency[b][a] = (i, -1)
    groups = main.components(adjacency, ((a, b) for a, b, _ in pairs))
    assert sorted(groups) == physical_classes(regmap)
    closed = []
    for group in groups:
        for start in group[:-1]:
            paths = {start: ()}
            pending = deque([start])
            while pending:
                current = pending.popleft()
                for end, link in sorted(adjacency[current].items()):
                    if end not in paths:
                        paths[end] = (*paths[current], link)
                        pending.append(end)
            assert set(paths) == set(group)
            closed.extend((start, end, paths[end]) for end in group if start < end)
    assert len(closed) == sum(len(group) * (len(group) - 1) // 2 for group in groups)
    assert {tuple(sorted((a, b))) for a, b, _ in closed} >= regmap.keys()
    return closed, groups


def check_physical_path(row, pairs, regmap):
    start, end, links = row
    point = start
    for i, sign in links:
        a, b, tags = pairs[i]
        registrations = regmap[tuple(sorted((a, b)))]
        assert (a, b) == registrations[0][1:] and list(tags) == [tag for tag, _, _ in registrations]
        assert sign in (1, -1)
        if sign < 0:
            a, b = b, a
        assert a == point
        point = b
    assert point == end


def raw_rows(pairs, closed, primary, physical):
    return {i: graph.Edge(i, primary[a[0]][a[1]], primary[b[0]][b[1]], b[1] - a[1])
            for i, (a, b, _) in enumerate(closed)}, {
        i: (physical[a[0]][a[1]], physical[b[0]][b[1]], b[1] - a[1])
        for i, (a, b, _) in enumerate(closed)
    }


def checked(subset, closed, pairs, regmap, token_data, deadline):
    edges, physical = token_data
    row = main.grading([edges[i] for i in subset], {i: physical[i] for i in subset},
                       [max(0, deadline - process_time())], attempt_placement=True)
    if "proof" in row:
        for i, _ in row["proof"]["steps"]:
            check_physical_path(closed[i], pairs, regmap)
    return row


def residue_rows(pairs, closed, regmap, token_data, deadline):
    by_residue, by_body_and_residue = defaultdict(list), defaultdict(list)
    for i, (a, b, _) in enumerate(closed):
        if (b[1] - a[1]) % PERIOD == 0:
            by_residue[a[1] % PERIOD].append(i)
            if a[0] == b[0]:
                by_body_and_residue[a[0], a[1] % PERIOD].append(i)
    residues = [checked(by_residue[r], closed, pairs, regmap, token_data, deadline) for r in range(PERIOD)]
    locals_ = [{"body": replay.SHORT[b], "residue": r,
                **checked(indices, closed, pairs, regmap, token_data, deadline)}
               for (b, r), indices in sorted(by_body_and_residue.items())]
    return residues, locals_


def refine_partition(word, closed, pairs, regmap, token_data, deadline):
    subsets = defaultdict(list)
    for i, (a, b, _) in enumerate(closed):
        if word[a[1] % PERIOD] == word[b[1] % PERIOD]:
            subsets[word[a[1] % PERIOD]].append(i)
    return [checked(subsets[s], closed, pairs, regmap, token_data, deadline) for s in range(max(word) + 1)]


def is_compatible(row):
    return row["status"] in {"SAT", "SPARSE"}


def calibrate(pairs, closed, regmap):
    toy_pairs = [((0, 0), (1, 1), ["A"]), ((1, 1), (2, 4), ["B"])]
    toy_regmap = {tuple(sorted((a, b))): [(tags[0], a, b)] for a, b, tags in toy_pairs}
    toy_closed, _ = closed_pairs(toy_pairs, toy_regmap)
    toy_eligible = [i for i, (a, b, _) in enumerate(toy_closed) if (a[1] - b[1]) % 4 == 0]
    assert len(toy_eligible) == 1
    check_physical_path(toy_closed[toy_eligible[0]], toy_pairs, toy_regmap)
    assert abs(toy_closed[toy_eligible[0]][1][1] - toy_closed[toy_eligible[0]][0][1]) == 4
    cert, _ = graph.traverse([graph.Edge(toy_eligible[0], 2, 2, 4)], 5)
    assert cert["kind"] == "CYCLE"
    for omitted in toy_regmap:
        keep = [(a, b, tags) for a, b, tags in toy_pairs if tuple(sorted((a, b))) != omitted]
        toy, _ = closed_pairs(keep, {pair: v for pair, v in toy_regmap.items() if pair != omitted})
        assert all((a[1] - b[1]) % 4 != 0 for a, b, _ in toy)
    output = []
    for i in range(6):
        residues = Random(f"W116/C/schedule/{i}").sample(range(PERIOD), PERIOD)
        partition = tuple(schedules.mask(residues[k:k + 5]) for k in range(0, PERIOD, 5))
        word = schedules.word_from(partition, PERIOD)
        assert any(not any(block == schedules.mask((s + j) % PERIOD for j in range(5))
                           for s in range(PERIOD)) for block in partition)
        packets = schedules.make_plant(pairs, schedules.active_row_clocks(word), f"W116/C/packet/{i}")
        checks = []
        for packet in packets:
            tokens = raw_rows(pairs, closed, packet, packet)
            residue, local = residue_rows(pairs, closed, regmap, tokens, float("inf"))
            groups = refine_partition(word, closed, pairs, regmap, tokens, float("inf"))
            assert all(map(is_compatible, residue + local + groups))
            checks.append({"residue_status": [r["status"] for r in residue],
                           "local_blocks": len(local), "full_status": [r["status"] for r in groups]})
        output.append({"word": word, "packets": checks})
    return output


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    closed, groups = closed_pairs(pairs, regmap)
    for row in closed:
        check_physical_path(row, pairs, regmap)
    calibration = calibrate(pairs, closed, regmap)
    original = json.loads((main.OUT / "balanced.json").read_bytes())
    assert original["status"] == "COMPLETE" and original["atlas_sha256"] == main.digest(atlas)
    deadline = process_time() + 240.0
    raw, eye, physical = main.load_eye()
    assert original["input_sha256"] == {path: main.digest(data) for path, data in raw.items()}
    tokens = raw_rows(pairs, closed, eye, physical)
    residue, local = residue_rows(pairs, closed, regmap, tokens, deadline)
    partitions, counts = [], Counter()
    for previous in original["survivors"]:
        mask = previous["partition"]
        refined = refine_partition(schedules.word_from(mask, PERIOD), closed, pairs, regmap, tokens, deadline)
        status = schedules.split_status(refined)
        counts[status] += 1
        partitions.append({"partition": mask, "status": status,
                           "groups": [{k: row[k] for k in ("status", "proof", "physical_pairs", "coordinates")
                                       if k in row and (status != "IMPOSSIBLE" or k != "coordinates")}
                                      for row in refined]})
        if process_time() >= deadline:
            break
    main.dump("closure.json", {"calibration": calibration, "tiny_hidden_pair": "PASS", "closed_pairs": closed,
                              "physical_classes": dict(Counter(map(len, groups))), "residues": residue,
                              "body_residues": local, "partitions": partitions, "partition_status": dict(counts),
                              "code_sha256": main.digest(main.Path(__file__).read_bytes()),
                              "counted_partitions": sum(counts.values()), "cpu_s": process_time() - start})
    print(f"closure: {len(closed)} pairs, {dict(counts)}; {process_time() - start:.3f} CPU s")


if __name__ == "__main__":
    run()
