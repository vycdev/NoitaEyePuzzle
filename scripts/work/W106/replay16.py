"""Independent replay for the sixteen-edge shape with four common columns."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
import random
from time import process_time

from capacity import capacity_plant
from join17 import append_arrows, load_rows, normalized, row_arrows
from replay import placed_maps, row_replay
from run import (GENERATED, RESULTS, closure, complete_edges, invoke, load_maps, packet, planted,
                 save, solve, utc, verify_witness)


def direct_products(maps):
    """For full maps, the three column paths must induce one row transition."""
    forward = [tuple(y for _, y in arrows) for arrows in maps]
    inverse = [tuple(p.index(x) for x in range(len(p))) for p in forward]
    products = defaultdict(set)
    for i, j in permutations(range(len(maps)), 2):
        for a in (forward[i], inverse[i]):
            for b in (forward[j], inverse[j]):
                value = tuple(b[x] for x in a)
                products[value].add((1 << i) | (1 << j))
    return any(not (a & b or a & c or b & c)
               for paths in products.values() for a, b, c in combinations(paths, 3))


def full_map_cases():
    seed = 1063021
    rng = random.Random(seed)
    edges = complete_edges(2, 3)
    cases = []
    for i in range(48):
        count = 8
        maps = []
        if i >= 32:
            maps, _ = planted(6, 2, 3, edges, [6] * 6, seed + i)
            count = 2
        maps += [tuple(enumerate(rng.sample(range(6), 6))) for _ in range(count)]
        rng.shuffle(maps)
        cases.append(maps)
    return seed, cases


def composition_controls(extra=2):
    seed, cases = full_map_cases()
    if extra == 3:
        noise = random.Random(1065021)
        for maps in cases:
            maps.insert(noise.randrange(len(maps) + 1), tuple(enumerate(noise.sample(range(6), 6))))
    edges = complete_edges(2, 3)
    data = "".join(packet(6, 2, 3, edges, maps, 2) for maps in cases)
    mode = "--subset-three" if extra == 3 else "--subset-two"
    results = invoke("bipartite", data, 120, ("", mode))
    assert len(results) == len(cases)
    outcomes = Counter()
    for maps, result in zip(cases, results):
        expected = "SAT" if direct_products(maps) else "UNSAT"
        assert result["status"] == expected
        if expected == "SAT":
            verify_witness(6, 2, 3, edges, maps, result["witness"])
        outcomes[expected] += 1
    assert outcomes["SAT"] and outcomes["UNSAT"]
    return {"cases": len(cases), "seed": seed, "spare_maps": extra, "outcomes": outcomes}


def complete_shape(maps, anchors, rows, cap):
    started = process_time()
    color_cpu = 0.0
    counts = Counter()

    def used_cpu():
        return process_time() - started + color_cpu

    for index, three in rows:
        counts["degree_three_rows"] += 1
        arrows, edges, ids = placed_maps(maps, anchors[index], three)
        vacant = three.index(-1)
        available = sorted(set(range(len(maps))) - set(ids))
        for other in range(4):
            if other == vacant:
                continue
            for ids2 in permutations(available, 2):
                for flips in product((0, 1), repeat=2):
                    if used_cpu() >= cap:
                        return {"status": "UNKNOWN", "counts": counts, "cpu_s": used_cpu()}
                    counts["two_edge_row_trials"] += 1
                    extra = [-1] * 4
                    extra[vacant], extra[other] = [2 * i + f for i, f in zip(ids2, flips)]
                    added = row_arrows(extra, 7, maps)
                    more_ids, more_arrows, more_edges = map(list, zip(*added))
                    current = ids + more_ids, arrows + more_arrows, edges + more_edges
                    _, path = closure(83, 8, current[1], current[2])
                    if path:
                        continue
                    counts["two_edge_rows_consistent"] += 1
                    unused = sorted(set(available) - set(more_ids))
                    for order in permutations(unused, 3):
                        for directions in product((0, 1), repeat=3):
                            if used_cpu() >= cap:
                                return {"status": "UNKNOWN", "counts": counts, "cpu_s": used_cpu()}
                            counts["last_column_trials"] += 1
                            full = tuple(items.copy() for items in current)
                            for a, i, orientation in zip((0, 6, 7), order, directions):
                                append_arrows(full, 2 * i + orientation, (a, 8), maps)
                            _, path = closure(83, 9, full[1], full[2])
                            if path:
                                continue
                            counts["collision_free_leaves"] += 1
                            assigned = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                                        for i, pair in zip(full[0], normalized(full[2]))}
                            slots = tuple(sorted(assigned))
                            budget = cap - used_cpu()
                            if budget <= 0:
                                return {"status": "UNKNOWN", "counts": counts, "cpu_s": used_cpu()}
                            color = solve(83, 4, 5, slots, maps, min(5, budget), list(map(assigned.get, slots)))
                            color_cpu += color["cpu_s"]
                            if color["status"] in ("SAT", "UNKNOWN"):
                                return {"status": color["status"], "counts": counts,
                                        "coloring": color, "cpu_s": used_cpu()}
    return {"status": "EXHAUSTED", "counts": counts, "cpu_s": used_cpu()}


def control():
    data = json.loads((RESULTS / "capacity_controls.json").read_text())
    template = data["topology_classes"]["templates"][0]
    assert template["common_columns"] == 4
    edges, maps, planted_charts = capacity_plant(template, 106301)
    directed = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                for i, pair in enumerate(planted_charts["pairs"]) if tuple(pair) != (-1, -1)}
    columns = [b for b in range(4, 9) if (1, b) in edges]
    anchor = tuple(directed[(a, b)] for b in columns for a in (0, 1))
    row_path = GENERATED / "replay16_control.rows"
    retained = row_replay(83, maps, [anchor], 10, row_path)
    assert retained["status"] == "EXHAUSTED"
    rows = load_rows(row_path)
    result = complete_shape(maps, [anchor], rows, 15)
    assert result["status"] == "SAT", result
    return {"degree_three_rows": len(rows), "completion": result}


def main():
    save("replay16_controls", {"composition": composition_controls(), "planted_template": control()})
    maps, hashes = load_maps()
    witness = json.loads((RESULTS / "join17_eye.json").read_text())
    assert witness["status"] == "EXHAUSTED" and witness["inputs"] == hashes
    anchors = json.loads((GENERATED / "slabs4.json").read_text())
    result = complete_shape(maps, anchors, witness["degree_three_assignments"], 90)
    result.update({"inputs": hashes, "finished": utc()})
    save("replay16_four_columns", result)


if __name__ == "__main__":
    main()
