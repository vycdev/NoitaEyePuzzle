"""Independent permutation oracles and a read-only physical Eye replay."""

import argparse
from collections import Counter, defaultdict
import csv
from itertools import combinations, permutations
import json
from pathlib import Path
from time import perf_counter


ROOT = Path(__file__).resolve().parents[3]
NAMES = ("C", "D", "index_two", "AGL", "A", "S")
WINDOWS = {"east3": (24, 38), "west3": (23, 37)}


def affine_tables(p):
    squares = {x * x % p for x in range(1, p)}
    tables = {name: set() for name in NAMES[:4]}
    for a in range(1, p):
        for b in range(p):
            perm = tuple((b + a * x) % p for x in range(p))
            tables["AGL"].add(perm)
            if a in squares:
                tables["index_two"].add(perm)
            if a in (1, p - 1):
                tables["D"].add(perm)
            if a == 1:
                tables["C"].add(perm)
    return tables


def inversion_even(perm):
    return sum(a > b for a, b in combinations(perm, 2)) % 2 == 0


def literal_signature(perm):
    remaining = set(range(len(perm)))
    cycle_sizes = []
    while remaining:
        start = remaining.pop()
        x, size = perm[start], 1
        while x != start:
            remaining.remove(x)
            x = perm[x]
            size += 1
        cycle_sizes.append(size)
    return tuple(sorted(cycle_sizes))


def shape_sets(p):
    return {name: {literal_signature(perm) for perm in tables}
            for name, tables in affine_tables(p).items()}


def exact_tiny():
    from family import injection_analysis

    result = {}
    for p in (3, 5, 7):
        shapes = shape_sets(p)
        domains = [d for width in range(p + 1) for d in combinations(range(p), width)]
        oracle = defaultdict(int)
        for perm in permutations(range(p)):
            shape = literal_signature(perm)
            included = [shape in shapes[n] for n in NAMES[:4]] + [inversion_even(perm), True]
            bits = sum(1 << i for i, member in enumerate(included) if member)
            for domain in domains:
                restriction = tuple((x, perm[x]) for x in domain)
                oracle[restriction] |= bits

        checked = 0
        accepted = Counter()
        for domain in domains:
            for images in permutations(range(p), len(domain)):
                restriction = tuple(zip(domain, images))
                check = injection_analysis(p, dict(restriction))["groups"]
                want = {name: bool(oracle[restriction] & (1 << i))
                        for i, name in enumerate(NAMES)}
                assert check == want, (p, restriction, check, want)
                accepted.update(name for name, yes in want.items() if yes)
                checked += 1
        assert checked == len(oracle)
        result[p] = {"partial_injections": checked, "group_comparisons": checked * len(NAMES),
                     "full_permutations": sum(1 for _ in permutations(range(p))),
                     "accepted_per_group": {name: accepted[name] for name in NAMES}}
    return result


def literal_conflicts(edges):
    return {
        "same_input": [[i, j] for i, j in combinations(range(len(edges)), 2)
                       if edges[i][0] == edges[j][0] and edges[i][1] != edges[j][1]],
        "same_output": [[i, j] for i, j in combinations(range(len(edges)), 2)
                        if edges[i][1] == edges[j][1] and edges[i][0] != edges[j][0]],
    }


def component_sizes(edges):
    neighbors = defaultdict(set)
    origins = {x for x, _ in edges}
    for x, y in edges:
        neighbors[x].add(y)
        neighbors[y].add(x)

    closed, opened = [], []
    unvisited = set(neighbors)
    while unvisited:
        cluster = {unvisited.pop()}
        stack = list(cluster)
        while stack:
            additions = neighbors[stack.pop()] & unvisited
            stack.extend(additions)
            cluster.update(additions)
            unvisited.difference_update(additions)
        (closed if cluster <= origins else opened).append(len(cluster))
    return closed, opened


def can_place_83(closed, opened, signature):
    # Literal affine cycle types at degree 83 have at most one size of
    # nontrivial slot. The two size-41 slots can be checked by subset sums.
    slots = list(signature)
    for need in closed:
        if need not in slots:
            return False
        slots.remove(need)
    if not opened:
        return True
    sizes = [size for size in slots if size > 1]
    if not sizes or max(opened) > sizes[0]:
        return False
    assert len(set(sizes)) == 1
    capacity = sizes[0]
    if capacity == 2:
        return len(opened) <= len(sizes)
    if len(sizes) == 1:
        return sum(opened) <= capacity
    assert sizes == [41, 41]
    sums = 1
    for length in opened:
        sums |= sums << length
    lo = max(0, sum(opened) - capacity)
    return any(sums & (1 << length) for length in range(lo, capacity + 1))


def check_83(edges, recorded, shapes, synthetic=False):
    conflicts = literal_conflicts(edges)
    assert conflicts == recorded["conflicts"]
    if any(conflicts.values()):
        expected = dict.fromkeys(NAMES, False)
    else:
        unique = {tuple(edge) for edge in edges}
        closed, opened = component_sizes(unique)
        assert sorted(closed) == sorted(map(len, recorded["cycles"]))
        assert sorted(opened) == sorted(map(len, recorded["paths"]))
        exact_shapes = {name: {shape for shape in bank if can_place_83(closed, opened, shape)}
                        for name, bank in shapes.items()}
        for name, shapes_for_group in exact_shapes.items():
            assert shapes_for_group == set(map(tuple, recorded["compatible_cycle_types"][name]))
        expected = {name: bool(shapes_for_group) for name, shapes_for_group in exact_shapes.items()}

        free = 83 - len(unique)
        assert free == recorded["free_images"]
        assert synthetic or free >= 2
        if synthetic:
            # Independently complete by ordered unused images, then flip by a swap.
            perm = dict(unique)
            remaining_dom = sorted(set(range(83)) - perm.keys())
            remaining_image = sorted(set(range(83)) - set(perm.values()))
            perm.update(zip(remaining_dom, remaining_image))
            trial = [perm[x] for x in range(83)]
            even = inversion_even(trial)
            if free >= 2:
                x, y = remaining_dom[:2]
                trial[x], trial[y] = trial[y], trial[x]
                assert inversion_even(trial) != even
            else:
                assert recorded["forced_completion_even"] == even
        else:
            even = True  # There are always two free images to exchange here.
        expected.update(A=free >= 2 or even, S=True)
    assert recorded["groups"] == expected, (edges, recorded, expected)
    return conflicts


def audit_controls(data, shapes):
    for case in data["map_controls"]:
        check_83(case["edges"], case["result"], shapes, synthetic=True)
        assert [n for n in NAMES if case["result"]["groups"][n]] == case["expected"]

    literal = affine_tables(83)
    supplied_edges = 0
    for plant in data["plants"]:
        group = plant["group"]
        for letter in plant["letters"]:
            perm = tuple(plant["bank"][letter["letter"]])
            assert set(perm) == set(range(83))
            if group in literal:
                assert perm in literal[group]
            if group == "A":
                assert inversion_even(perm)
            moves = [r["edge"] for r in letter["transitions"]]
            assert all(perm[x] == y for x, y in moves)
            check_83(moves, letter, shapes, synthetic=True)
            supplied_edges += len(moves)

    for letter in data["paired_control"]:
        check_83([r["edge"] for r in letter["transitions"]], letter, shapes, synthetic=True)
    return {"map_controls": len(data["map_controls"]), "planted_trace_pairs": len(data["plants"]),
            "observed_planted_transitions": supplied_edges, "matched_pattern_contradiction_pairs": 1}


def physical_cell(rows, number):
    remaining = number
    for top_row in range(0, len(rows), 2):
        bottom_row = top_row + 1
        top, bottom = rows[top_row], rows[bottom_row]
        count, remainder = divmod(len(top) + len(bottom), 3)
        assert remainder == 0
        if remaining >= count:
            remaining -= count
            continue
        column = 3 * (remaining // 2)
        if remaining % 2:
            coords = ((bottom_row, column + 2), (bottom_row, column + 1), (top_row, column + 2))
        else:
            coords = ((top_row, column), (top_row, column + 1), (bottom_row, column))
        digits = "".join(str(rows[r][c]) for r, c in coords)
        return {"index": number, "value": int(digits, 5), "digits_base5": digits, "coordinates": coords}
    raise ValueError(f"physical glyph outside body: {number}")


def audit_eye(data, shapes):
    required = {(panel, i) for panel, (start, stop) in WINDOWS.items() for i in range(start - 1, stop)}
    with (ROOT / "data/derived/trigrams.csv").open(encoding="utf-8", newline="") as handle:
        supplied = {}
        for row in csv.DictReader(handle):
            key = row["message"], int(row["index"])
            if key in required:
                assert key not in supplied, key
                supplied[key] = row
    assert set(supplied) == required
    json_rows = json.loads((ROOT / "data/derived/messages.json").read_text(encoding="utf-8"))["messages"]
    physical = {}
    for panel, i in sorted(required):
        cell = physical_cell(json_rows[panel]["rows"], i)
        csv_row = supplied[panel, i]
        assert cell["digits_base5"] == csv_row["digits_base5"], (panel, i)
        assert cell["value"] == int(csv_row["value"]), (panel, i)
        physical[panel, i] = cell

    assert len(data["letters"]) == 14
    conflicting = []
    observed = {name: True for name in NAMES}
    for offset, result in enumerate(data["letters"]):
        assert result["letter"] == offset
        rows = []
        for panel, (start, stop) in WINDOWS.items():
            x = physical[panel, start + offset - 1]
            y = physical[panel, start + offset]
            rows.append({"letter": offset, "panel": panel, "from_index": x["index"],
                         "to_index": y["index"], "edge": [x["value"], y["value"]]})
        assert result["transitions"] == rows
        conflicts = check_83([row["edge"] for row in rows], result, shapes)
        for group, survives in result["groups"].items():
            observed[group] &= survives
        if any(conflicts.values()):
            conflicting.append({"letter": offset, "conflicts": conflicts, "physical": {
                panel: [physical[panel, start + offset - 1], physical[panel, start + offset]]
                for panel, (start, _) in WINDOWS.items()
            }})
    assert observed == data["pair_compatible_by_group"]
    return {"literal_cells_checked": len(required), "events_checked": 2 * len(data["letters"]),
            "conflicts_physically_replayed": conflicting, "pair_groups": observed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("mode", choices=("controls", "eye"))
    parser.add_argument("input", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    started = perf_counter()
    data = json.loads(args.input.read_text(encoding="utf-8"))
    shapes = shape_sets(83)
    if args.mode == "controls":
        result = {"controls": audit_controls(data, shapes), "tiny_exhaustive": exact_tiny(),
                  "affine_literal_maps": {name: len(maps) for name, maps in affine_tables(83).items()}}
    else:
        result = audit_eye(data, shapes)
    result["seconds"] = perf_counter() - started
    args.output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")


if __name__ == "__main__":
    main()
