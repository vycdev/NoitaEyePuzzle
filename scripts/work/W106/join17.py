"""Independently join the surviving 17-edge pattern from its two extra rows."""

from collections import Counter, defaultdict
from itertools import combinations, permutations, product
import json
from time import perf_counter, process_time

from boundary import plant_at
from replay import placed_maps, row_replay
from run import GENERATED, RESULTS, closure, load_maps, save, solve, utc


def row_arrows(choices, row, maps):
    records = []
    for col, c in enumerate(choices, 2):
        if c >= 0:
            pair = (col, row) if c % 2 else (row, col)
            records.append((c // 2, maps[c // 2], pair))
    return records


def append_arrows(parts, index, pair, maps):
    a, b = pair
    ids, relabelings, pairs = parts
    if index % 2:
        a, b = b, a
    ids.append(index // 2)
    relabelings.append(maps[index // 2])
    pairs.append((a, b))


def normalized(edges):
    # Rows 0,1,6,7 are followed by columns 2,3,4,5,8 in the right-side packet.
    chart = (0, 1, 4, 5, 6, 7, 2, 3, 8)
    return [(chart[a], chart[b]) for a, b in edges]


def join(maps, anchors, rows, cap):
    started = process_time()
    counts = Counter()
    collision = {}
    grouped = defaultdict(list)
    for index, choices in rows:
        grouped[index].append(choices)

    for index, options in grouped.items():
        anchor = anchors[index]
        base_maps, base_edges, base_ids = placed_maps(maps, anchor)
        for upper, lower in combinations(options, 2):
            counts["candidate_row_pairs"] += 1
            if upper.index(-1) == lower.index(-1):
                counts["same_missing_column"] += 1
                continue
            candidate = row_arrows(upper, 6, maps) + row_arrows(lower, 7, maps)
            ids, arrows, edges = map(list, zip(*candidate))
            if len(set(ids)) != len(ids):
                counts["reused_map"] += 1
                continue
            ids, arrows, edges = base_ids + ids, base_maps + arrows, base_edges + edges
            _, path = closure(83, 8, arrows, edges)
            if path:
                counts["row_merge_collision"] += 1
                collision.setdefault("rows", {"map_ids": ids, "pairs": edges, "path": path})
                continue
            counts["consistent_row_pairs"] += 1
            unused = sorted(set(range(len(maps))) - set(ids))
            for order in permutations(unused, 3):
                for flips in product((0, 1), repeat=3):
                    if process_time() - started >= cap:
                        return {"status": "UNKNOWN", "counts": counts, "collision": collision,
                                "cpu_s": process_time() - started}
                    counts["last_column_trials"] += 1
                    full_ids, full_arrows, full_edges = ids.copy(), arrows.copy(), edges.copy()
                    for row, i, flip in zip((0, 6, 7), order, flips):
                        append_arrows((full_ids, full_arrows, full_edges), 2 * i + flip, (row, 8), maps)
                    _, path = closure(83, 9, full_arrows, full_edges)
                    if path:
                        collision.setdefault("last_column", {"map_ids": full_ids,
                                                             "pairs": full_edges, "path": path})
                        continue
                    counts["collision_free_leaves"] += 1
                    assigned = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
                                for i, pair in zip(full_ids, normalized(full_edges))}
                    slots = tuple(sorted(assigned))
                    remain = cap - (process_time() - started)
                    if remain <= 0:
                        return {"status": "UNKNOWN", "counts": counts, "collision": collision,
                                "cpu_s": process_time() - started}
                    colored = solve(83, 4, 5, slots, maps, min(5, remain), list(map(assigned.get, slots)))
                    if colored["status"] in ("SAT", "UNKNOWN"):
                        return {"status": colored["status"], "counts": counts, "coloring": colored,
                                "collision": collision, "cpu_s": process_time() - started}
    return {"status": "EXHAUSTED", "counts": counts, "collision": collision,
            "cpu_s": process_time() - started}


def load_rows(path, degree=3):
    rows = []
    for line in path.read_text().splitlines():
        anchor, *choices = map(int, line.split())
        assert len(choices) == 4 and choices.count(-1) == 4 - degree
        rows.append((anchor, tuple(choices)))
    assert len(rows) == len(set(rows))
    return rows


def check_plant():
    edges, maps, witness = plant_at("distinct", 106203)
    lookup = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1])
              for i, pair in enumerate(witness["pairs"]) if tuple(pair) != (-1, -1)}
    columns = [b for b in range(4, 9) if (1, b) in edges]
    anchor = tuple(lookup[(a, b)] for b in columns for a in range(2))
    control_path = GENERATED / "join17_control.rows"
    retained = row_replay(83, maps, [anchor], 10, control_path)
    assert retained["status"] == "EXHAUSTED"
    actual = load_rows(control_path)
    base_maps, base_pairs, used = placed_maps(maps, anchor)
    expected = []
    menu = 0
    for target in combinations(range(4), 3):
        for assigned in permutations(sorted(set(range(len(maps))) - set(used)), 3):
            for flips in product((0, 1), repeat=3):
                menu += 1
                choices = [-1] * 4
                for c, i, f in zip(target, assigned, flips):
                    choices[c] = 2 * i + f
                extra_maps, extra_pairs = [], []
                for i, arrows, edge in row_arrows(choices, 6, maps):
                    extra_maps.append(arrows)
                    extra_pairs.append(edge)
                _, path = closure(83, 7, base_maps + extra_maps, base_pairs + extra_pairs)
                if not path:
                    expected.append((0, tuple(choices)))
    assert sorted(expected) == sorted(actual)
    result = join(maps, [anchor], actual, 15)
    assert result["status"] == "SAT" and result["coloring"]["replay"]["arrows"] == 413
    return {"all_oriented_trials": menu, "degree_three_extensions": len(actual), "join": result}


def main():
    start, wall = utc(), perf_counter()
    control = check_plant()
    save("join17_control", control)
    maps, hashes = load_maps()
    base = json.loads((RESULTS / "four_column_slabs.json").read_text())
    assert base["inputs"] == hashes
    anchors = json.loads((GENERATED / "slabs4.json").read_text())
    path = GENERATED / "join17_eye.rows"
    retained = row_replay(83, maps, anchors, 90, path)
    rows = load_rows(path)
    assert len(rows) == retained["survived"][3]
    for index, choices in rows:
        mm, pp, _ = placed_maps(maps, anchors[index], choices)
        _, path = closure(83, 7, mm, pp)
        assert not path
    if retained["status"] == "EXHAUSTED":
        assert retained["survived"] == base["survived"] and retained["rejected"] == base["rejected"]
    result = join(maps, anchors, rows, 60)
    if retained["status"] != "EXHAUSTED" and result["status"] != "SAT":
        result["status"] = "UNKNOWN"
    result.update({"retained_by_degree": retained["survived"], "retention_cpu_s": retained["cpu_s"],
                   "anchors_with_degree_three_rows": len({i for i, _ in rows}),
                   "degree_three_assignments": rows,
                   "started": start, "finished": utc(), "wall_s": perf_counter() - wall,
                   "inputs": hashes})
    save("join17_eye", result)


if __name__ == "__main__":
    main()
