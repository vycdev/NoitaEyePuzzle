"""Check whether the nine-chart bipartite maximum is 17 of the 18 saved maps."""

from collections import Counter
from functools import lru_cache
from itertools import combinations, combinations_with_replacement, permutations
import json
import random
from time import perf_counter

from replay import maximal_cliques, path_data, row_replay
from run import (DOMAIN_SIZES, GENERATED, RESULTS, complete_edges, direct_feasible, injections, invoke,
                 load_maps, packet, planted, save, solve, utc, verify_witness)

SHAPES = {
    "same": ((1, 8), (2, 8), (3, 8)),
    "double": ((1, 8), (2, 8), (3, 7)),
    "distinct": ((1, 8), (2, 7), (3, 6)),
}


def verify_partition():
    deletions = list(combinations(complete_edges(4, 5), 3))
    three_rows = {row for row in deletions if len({a for a, _ in row}) == 3}
    classified = Counter(tuple(sorted(Counter(b for _, b in row).values())) for row in three_rows)
    assert classified == {(3,): 20, (1, 2): 240, (1, 1, 1): 240}
    for missing in SHAPES.values():
        orbit = {tuple(sorted((p[a], q[b - 4]) for a, b in missing))
                 for p in permutations(range(4)) for q in permutations(range(4, 9))}
        assert orbit <= three_rows
        three_rows -= orbit
    assert not three_rows
    return {"deletion_sets": len(deletions), "two_full_rows_or_more": 640,
            "classes_requiring_search": {str(k): n for k, n in classified.items()}}


def graph(name):
    return tuple(edge for edge in complete_edges(4, 5) if edge not in SHAPES[name])


def choose_slab(left, right, edges, pairs):
    lookup = {tuple(sorted(pair)): 2 * j + int(pair[0] > pair[1])
              for j, pair in enumerate(pairs) if tuple(pair) != (-1, -1)}
    shared = {b for b in range(left, left + right) if (0, b) in edges and (1, b) in edges}
    return [lookup[(a, b)] if a < 2 and b in shared else -1 for a, b in edges]


def tiny():
    @lru_cache(maxsize=None)
    def direct(left, right, edges, maps):
        return direct_feasible(2, left + right, edges, maps)

    partial = tuple(injections(2))
    rows = []
    for left, right in ((2, 2), (2, 3)):
        edges = complete_edges(left, right)
        rows.extend((left, right, edges, maps)
                    for maps in combinations_with_replacement(partial, len(edges) + 1))
    rng = random.Random(106200)
    for left, right, removed in ((3, 3, ((1, 5), (2, 5))), (3, 3, ((1, 5),))):
        edges = tuple(edge for edge in complete_edges(left, right) if edge not in removed)
        for i in range(24):
            if i < 12:
                maps, _ = planted(2, left, right, edges, [rng.randrange(1, 3) for _ in edges], 106220 + i)
                maps = maps + [rng.choice(partial)]
            else:
                maps = [rng.choice(partial[1:]) for _ in range(len(edges) + 1)]
            rows.append((left, right, edges, tuple(sorted(maps))))
    expected = []
    for left, right, edges, maps in rows:
        possible = any(direct(left, right, edges, maps[:i] + maps[i + 1:]) == "SAT"
                       for i in range(len(maps)))
        expected.append("SAT" if possible else "UNSAT")
    data = "".join(packet(2, *row, 2) for row in rows)
    received = invoke("bipartite", data, 120, ("", "--subset"))
    assert len(received) == len(rows)
    counts = Counter()
    for (left, right, edges, maps), status, result in zip(rows, expected, received):
        assert status == result["status"], (left, right, edges, maps, status, result)
        if status == "SAT":
            replay = verify_witness(2, left, right, edges, maps, result["witness"])
            assert len(replay["omitted_maps"]) == 1
        counts[status] += 1
    return {"cases": len(rows), "statuses": counts, "direct_distinct_map_sets": direct.cache_info().currsize,
            "native_cpu_s": sum(row["cpu_s"] for row in received)}


def order_three_controls():
    full = tuple(tuple(enumerate(p)) for p in permutations(range(3)))
    rows = [(2, 2, complete_edges(2, 2), maps) for maps in combinations_with_replacement(full, 5)]
    rng = random.Random(106204)
    rows += [(2, 3, complete_edges(2, 3), tuple(rng.choices(full, k=7))) for _ in range(48)]

    @lru_cache(maxsize=None)
    def direct(left, right, edges, maps):
        return direct_feasible(3, left + right, edges, maps)

    input_rows = "".join(packet(3, *row, 2) for row in rows)
    observed = invoke("bipartite", input_rows, 120, ("", "--subset"))
    assert len(observed) == len(rows)
    statuses = Counter()
    for (left, right, edges, maps), result in zip(rows, observed):
        valid = any(direct(left, right, edges, tuple(sorted(maps[:i] + maps[i + 1:]))) == "SAT"
                    for i in range(len(maps)))
        status = "SAT" if valid else "UNSAT"
        assert result["status"] == status
        if valid:
            verify_witness(3, left, right, edges, maps, result["witness"])
        statuses[status] += 1
    assert statuses["UNSAT"]
    save("boundary_order_three", {"cases": len(rows), "seed": 106204, "statuses": statuses,
                                  "finished": utc()})


def plant_at(name, seed):
    edges = graph(name)
    maps, witness = planted(83, 4, 5, edges, DOMAIN_SIZES[:-1], seed)
    noise = random.Random(seed ^ 217)
    decoy = tuple(sorted(zip(noise.sample(range(83), 27), noise.sample(range(83), 27))))
    index = noise.randrange(18)
    maps.insert(index, decoy)
    witness["pairs"].insert(index, (-1, -1))
    verify_witness(83, 4, 5, edges, maps, witness)
    return edges, maps, witness


def controls():
    small = tiny()
    plants = {}
    four_column = {}
    for i, name in enumerate(SHAPES, 1):
        edges, maps, witness = plant_at(name, 106200 + i)
        lookup = {tuple(sorted(pair)): 2 * j + int(pair[0] > pair[1])
                  for j, pair in enumerate(witness["pairs"]) if tuple(pair) != (-1, -1)}
        shared = [b for b in range(4, 9) if (0, b) in edges and (1, b) in edges]
        anchor = tuple(lookup[(a, b)] for b in shared for a in range(2))
        expected = max(sum((a, b) in edges for b in shared) for a in (2, 3))
        row = row_replay(83, maps, [anchor], 10)
        assert row["status"] == "EXHAUSTED" and row["survived"][expected] > 0
        four_column[name] = {"expected_minimum_degree": expected, "replay": row}
        result = solve(83, 4, 5, edges, maps, 30)
        assert result["status"] != "UNSAT"
        plants[name] = {"blind": result, "plant": witness}
        if result["status"] == "UNKNOWN":
            slab = choose_slab(4, 5, edges, witness["pairs"])
            anchored = solve(83, 4, 5, edges, maps, 5, slab)
            assert anchored["status"] == "SAT"
            plants[name]["supplied_slab"] = anchored
    output = {"topologies": verify_partition(), "tiny": small, "plants": plants,
              "four_column_controls": four_column, "validated": list(plants), "finished": utc()}
    save("boundary_controls", output)


def four_slabs():
    start, wall = utc(), perf_counter()
    validation = json.loads((RESULTS / "boundary_controls.json").read_text())
    assert validation["validated"] == list(SHAPES)
    independent = json.loads((RESULTS / "independent.json").read_text())
    maps, hashes = load_maps()
    assert hashes == independent["inputs"]
    paths, adjacency = path_data(len(maps), (GENERATED / "k36.eye_catalog").read_bytes())
    anchors = sorted({tuple(choice for index in slab for choice in paths[index])
                      for clique in maximal_cliques(adjacency) if len(clique) >= 4
                      for slab in combinations(clique, 4)})
    result = row_replay(83, maps, anchors, 120)
    result.update({"slabs": len(anchors), "inputs": hashes, "started": start, "finished": utc(),
                   "wall_s": perf_counter() - wall})
    save("four_column_slabs", result)
    (GENERATED / "slabs4.json").write_text(json.dumps(anchors) + "\n")


def eye():
    maps, hashes = load_maps()
    verify = json.loads((RESULTS / "boundary_order_three.json").read_text())
    assert verify["statuses"]["UNSAT"] > 0
    bound = json.loads((RESULTS / "four_column_slabs.json").read_text())
    assert bound["inputs"] == hashes
    attempted = {}
    for name in SHAPES:
        if name != "distinct" and bound["status"] == "EXHAUSTED" and not bound["survived"][4]:
            attempted[name] = {"status": "UNSAT", "obstruction": "No K3,4"}
        else:
            start, wall = utc(), perf_counter()
            edge_list = graph(name)
            trial = solve(83, 4, 5, edge_list, maps, 300)
            trial.update({"edges": edge_list, "started": start, "finished": utc(),
                          "wall_s": perf_counter() - wall})
            attempted[name] = trial
        save("boundary_eye", attempted)
        if attempted[name]["status"] == "SAT":
            return


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "order-three", "slabs", "eye"))
    stage = parser.parse_args().stage
    {"controls": controls, "order-three": order_three_controls, "slabs": four_slabs, "eye": eye}[stage]()
