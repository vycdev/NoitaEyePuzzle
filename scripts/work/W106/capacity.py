"""Classify 16-edge bipartite template candidates and try to attain the upper bound."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations
import json
import random
from time import perf_counter

from boundary import choose_slab
from run import (DOMAIN_SIZES, RESULTS, complete_edges, direct_feasible, invoke, load_maps,
                 packet, planted, save, solve, utc, verify_witness)

MOTIFS = ((6, (), "K2,6"), (5, (3,), "K2,5 plus degree three"),
          (4, (4,), "K3,4"), (4, (3, 3), "K2,4 plus two degree-three rows"))


def verify_row_pairs():
    record = json.loads((RESULTS / "join17_eye.json").read_text())
    assert record["status"] == "EXHAUSTED"
    by_anchor = defaultdict(list)
    for index, choices in record["degree_three_assignments"]:
        by_anchor[index].append(tuple(c // 2 for c in choices if c >= 0))
    pairs = count_sets = count_masks = 0
    for options in by_anchor.values():
        for a, b in combinations(options, 2):
            pairs += 1
            count_sets += not (set(a) & set(b))
            count_masks += not (sum(1 << x for x in a) & sum(1 << x for x in b))
    assert count_sets == count_masks == 0
    return {"paired_rows": pairs, "disjoint": count_sets}


def neighborhoods(left, right, edges):
    return [
        [set(b for a, b in edges if a == row) for row in range(left)],
        [set(a for a, b in edges if b == col) for col in range(left, left + right)],
    ]


def explicit_motif(groups):
    for width, thresholds, name in MOTIFS:
        for shore in groups:
            for a, b in combinations(range(len(shore)), 2):
                common = shore[a] & shore[b]
                for columns in combinations(sorted(common), width):
                    others = [len(set(columns) & sites) for c, sites in enumerate(shore) if c not in (a, b)]
                    if all(actual >= needed for actual, needed in
                           zip(sorted(others, reverse=True), thresholds)) and len(others) >= len(thresholds):
                        return name
    return "candidate"


def mask_motif(groups):
    predicates = [False] * len(MOTIFS)
    for shore in groups:
        rows = [sum(1 << b for b in targets) for targets in shore]
        for a, b in combinations(range(len(rows)), 2):
            common = rows[a] & rows[b]
            width = bin(common).count("1")
            if width < 4:
                continue
            sizes = [bin(common & row).count("1") for c, row in enumerate(rows) if c not in (a, b)]
            predicates[0] |= width >= 6
            predicates[1] |= width >= 5 and any(size >= 3 for size in sizes)
            predicates[2] |= any(size >= 4 for size in sizes)
            predicates[3] |= sum(size >= 3 for size in sizes) >= 2
    return next((row[2] for row, hit in zip(MOTIFS, predicates) if hit), "candidate")


def anchor_rows(left, right, missing):
    edges = [edge for edge in complete_edges(left, right) if edge not in missing]
    adj = neighborhoods(left, right, edges)[0]
    pair = max(combinations(range(left), 2), key=lambda ab: (
        len(adj[ab[0]] & adj[ab[1]]), max(len(adj[ab[0]]), len(adj[ab[1]]))))
    first, second = sorted(pair, key=lambda a: (-len(adj[a]), a))
    others = [a for a in range(left) if a not in pair]
    rename = {a: i for i, a in enumerate([first, second] + others)}
    return tuple(sorted((rename[a], b) for a, b in edges)), len(adj[first] & adj[second])


def classify():
    row_pairs = verify_row_pairs()
    candidates = []
    summary = {}
    for left, right in ((3, 6), (4, 5)):
        counts = Counter()
        viable = set()
        edges = complete_edges(left, right)
        for missing in combinations(edges, left * right - 16):
            reduced = set(edges) - set(missing)
            groups = neighborhoods(left, right, reduced)
            motif = explicit_motif(groups)
            assert mask_motif(groups) == motif
            counts[motif] += 1
            if motif == "candidate":
                viable.add(missing)
        summary[f"{left},{right}"] = counts
        while viable:
            missing = min(viable)
            orbit = {
                tuple(sorted((p[a], q[b - left]) for a, b in missing))
                for p in permutations(range(left)) for q in permutations(range(left, left + right))
            }
            assert orbit <= viable
            viable -= orbit
            edges, shared = anchor_rows(left, right, missing)
            candidates.append({"left": left, "right": right, "edges": edges, "orbit_size": len(orbit),
                               "common_columns": shared})
    candidates.sort(key=lambda c: -c["common_columns"])
    return {"degree_three_row_pairs": row_pairs, "labeled_graphs": summary, "templates": candidates}


def tiny_controls():
    rng = random.Random(106300)
    full = tuple(tuple(enumerate(p)) for p in permutations(range(3)))
    rows = []
    for left, right in ((2, 2), (2, 3)):
        edges = complete_edges(left, right)
        for _ in range(32):
            rows.append((left, right, edges, tuple(rng.choices(full, k=len(edges) + 2))))

    @lru_cache(maxsize=None)
    def direct(left, right, edges, maps):
        return direct_feasible(3, left + right, edges, maps)

    data = "".join(packet(3, *row, 2) for row in rows)
    received = invoke("bipartite", data, 120, ("", "--subset-two"))
    assert len(received) == len(rows)
    counts = Counter()
    for (left, right, edges, maps), result in zip(rows, received):
        possible = any(
            direct(left, right, edges, tuple(sorted(maps[k] for k in keep))) == "SAT"
            for keep in combinations(range(len(maps)), len(edges))
        )
        expected = "SAT" if possible else "UNSAT"
        assert result["status"] == expected
        if possible:
            replay = verify_witness(3, left, right, edges, maps, result["witness"])
            assert len(replay["omitted_maps"]) == 2
        counts[expected] += 1
    return {"cases": len(rows), "statuses": counts, "seed": 106300}


def capacity_plant(template, seed):
    left, right, edges = (template[k] for k in ("left", "right", "edges"))
    edges = tuple(map(tuple, edges))
    maps, supplied = planted(83, left, right, edges, DOMAIN_SIZES[:16], seed)
    noise = random.Random(seed ^ 217)
    for _ in range(2):
        decoy = tuple(sorted(zip(noise.sample(range(83), 27), noise.sample(range(83), 27))))
        index = noise.randrange(len(maps) + 1)
        maps.insert(index, decoy)
        supplied["pairs"].insert(index, (-1, -1))
    verify_witness(83, left, right, edges, maps, supplied)
    return edges, maps, supplied


def controls():
    small = tiny_controls()
    classified = classify()
    plants = []
    for i, template in enumerate(classified["templates"], 1):
        left, right = template["left"], template["right"]
        seed = 106300 + i
        edges, maps, supplied = capacity_plant(template, seed)
        result = solve(83, left, right, edges, maps, 30)
        assert result["status"] != "UNSAT"
        receipt = {"seed": seed, "plant": supplied, "without_assignment": result}
        if result["status"] == "UNKNOWN":
            slab = choose_slab(left, right, edges, supplied["pairs"])
            result = solve(83, left, right, edges, maps, 5, slab)
            assert result["status"] == "SAT"
            receipt["supplied_assignment"] = result
        plants.append(receipt)
    save("capacity_controls", {"topology_classes": classified, "tiny": small, "plants": plants,
                               "finished": utc()})


def eye():
    maps, hashes = load_maps()
    record = json.loads((RESULTS / "capacity_controls.json").read_text())
    templates = record["topology_classes"]["templates"]
    assert len(record["plants"]) == len(templates)
    attempts = []
    for template in templates:
        left, right, edges = (template[k] for k in ("left", "right", "edges"))
        start, wall = utc(), perf_counter()
        result = solve(83, left, right, tuple(map(tuple, edges)), maps, 300)
        result.update({"template": template, "started": start, "finished": utc(),
                       "wall_s": perf_counter() - wall, "inputs": hashes})
        attempts.append(result)
        save("capacity_eye", attempts)
        if result["status"] == "SAT":
            return


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "eye": eye}[stage]()
