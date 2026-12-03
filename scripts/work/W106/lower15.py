"""Check the sole admissible 15-edge template on the three-by-six split."""

from collections import Counter
from itertools import permutations, product
import json
import random
from time import process_time

from join17 import append_arrows, load_rows
from replay import placed_maps, row_replay
from run import (DOMAIN_SIZES, GENERATED, RESULTS, closure, complete_edges, load_maps,
                 planted, save, solve, utc, verify_witness)


def normalized(edges):
    # The third row is chart 6 in the independent replay.
    row_first = (0, 1, 3, 4, 5, 6, 2, 7, 8)
    return [(row_first[a], row_first[b]) for a, b in edges]


def two_edge_columns(maps, previous, available, row, column):
    for order in permutations(available, 2):
        for flips in product((0, 1), repeat=2):
            current = tuple(items.copy() for items in previous)
            for a, i, orientation in zip((row, 6), order, flips):
                append_arrows(current, 2 * i + orientation, (a, column), maps)
            yield order, current


def finish(maps, anchors, rows, cap):
    started = process_time()
    color_cpu = 0.0
    counts = Counter()

    def used_cpu():
        return process_time() - started + color_cpu

    for anchor_id, choices in rows:
        counts["degree_three_rows"] += 1
        arrows, edges, ids = placed_maps(maps, anchors[anchor_id], choices)
        previous = ids, arrows, edges
        remaining = sorted(set(range(len(maps))) - set(ids))
        for order, partial in two_edge_columns(maps, previous, remaining, 0, 7):
            if used_cpu() >= cap:
                return {"status": "UNKNOWN", "counts": counts, "cpu_s": used_cpu()}
            counts["first_column_trials"] += 1
            _, path = closure(83, 8, partial[1], partial[2])
            if path:
                continue
            counts["first_column_survivors"] += 1
            available = [i for i in remaining if i not in order]
            for _, full in two_edge_columns(maps, partial, available, 1, 8):
                if used_cpu() >= cap:
                    return {"status": "UNKNOWN", "counts": counts, "cpu_s": used_cpu()}
                counts["second_column_trials"] += 1
                _, path = closure(83, 9, full[1], full[2])
                if path:
                    continue
                counts["collision_free_leaves"] += 1
                assigned = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                            for i, pair in zip(full[0], normalized(full[2]))}
                slots = tuple(sorted(assigned))
                remaining_cpu = cap - used_cpu()
                if remaining_cpu <= 0:
                    return {"status": "UNKNOWN", "counts": counts, "cpu_s": used_cpu()}
                color = solve(83, 3, 6, slots, maps, min(5, remaining_cpu), list(map(assigned.get, slots)))
                color_cpu += color["cpu_s"]
                if color["status"] in ("SAT", "UNKNOWN"):
                    return {"status": color["status"], "counts": counts,
                            "coloring": color, "cpu_s": used_cpu()}
    return {"status": "EXHAUSTED", "counts": counts, "cpu_s": used_cpu()}


def control():
    seed = 106401
    missing = ((0, 8), (1, 7), (2, 6))
    edges = tuple(edge for edge in complete_edges(3, 6) if edge not in missing)
    maps, witness = planted(83, 3, 6, edges, DOMAIN_SIZES[:15], seed)
    rng = random.Random(seed ^ 217)
    for _ in range(3):
        decoy = tuple(sorted(zip(rng.sample(range(83), 27), rng.sample(range(83), 27))))
        i = rng.randrange(len(maps) + 1)
        maps.insert(i, decoy)
        witness["pairs"].insert(i, (-1, -1))
    verify_witness(83, 3, 6, edges, maps, witness)
    direct = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
              for i, pair in enumerate(witness["pairs"]) if tuple(pair) != (-1, -1)}
    anchor = tuple(direct[(a, b)] for b in range(3, 7) for a in range(2))
    file = GENERATED / "lower15_control.rows"
    rows = row_replay(83, maps, [anchor], 10, file)
    assert rows["status"] == "EXHAUSTED"
    answer = finish(maps, [anchor], load_rows(file), 15)
    assert answer["status"] == "SAT"
    return {"seed": seed, "three_edge_alternatives": rows["survived"][3], "search": answer}


def main():
    current = json.loads((RESULTS / "capacity_eye.json").read_text())
    if any(row["status"] == "SAT" for row in current):
        return
    control_result = control()
    save("lower15_control", control_result)
    maps, hashes = load_maps()
    witness = json.loads((RESULTS / "join17_eye.json").read_text())
    assert witness["status"] == "EXHAUSTED" and witness["inputs"] == hashes
    anchors = json.loads((GENERATED / "slabs4.json").read_text())
    result = finish(maps, anchors, witness["degree_three_assignments"], 120)
    result.update({"finished": utc(), "inputs": hashes})
    save("lower15_three_by_six", result)


if __name__ == "__main__":
    main()
