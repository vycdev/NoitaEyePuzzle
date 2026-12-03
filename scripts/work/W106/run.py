"""Packets, exact controls, evidence receipts, and independent chart replay for W106."""

import argparse
from collections import Counter, defaultdict, deque
import hashlib
from itertools import combinations, combinations_with_replacement, permutations, product
import json
from pathlib import Path
import random
import subprocess
import sys
from time import perf_counter, process_time

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W075"))
from verify import replay

HISTORY = Path("results/passage_map_group_structure_20261029")
RESULTS = Path("results/work/W106")
GENERATED = Path("generated/work_W106")
DOMAIN_SIZES = (22, 20, 21, 22, 20, 25, 25, 25, 27, 23, 30, 25, 25, 25, 28, 25, 25, 27)
TOPOLOGIES = {
    "k36": (3, 6, ()),
    "k45_left": (4, 5, ((3, 7), (3, 8))),
    "k45_right": (4, 5, ((2, 8), (3, 8))),
    "k45_disjoint": (4, 5, ((2, 7), (3, 8))),
}
CASE_NAMES = tuple(TOPOLOGIES)


def utc():
    return subprocess.check_output(["date", "-u", "+%Y-%m-%dT%H:%M:%SZ"], text=True).strip()


def save(name, value):
    target = RESULTS / (name + ".json")
    temporary = target.with_suffix(".json.tmp")
    temporary.write_text(json.dumps(value, indent=2, sort_keys=True) + "\n")
    temporary.replace(target)


def complete_edges(left, right):
    return tuple(product(range(left), range(left, left + right)))


def topology(name):
    left, right, missing = TOPOLOGIES[name]
    return left, right, tuple(edge for edge in complete_edges(left, right) if edge not in missing)


def verify_topologies():
    sides = [(left, 9 - left) for left in range(1, 5) if left * (9 - left) >= 18]
    assert sides == [(3, 6), (4, 5)]
    remaining = set(combinations(complete_edges(4, 5), 2))
    classes = Counter()
    for missing in remaining:
        x, y = missing
        classes[(x[0] == y[0], x[1] == y[1])] += 1
    assert classes == {(True, False): 40, (False, True): 30, (False, False): 120}
    orbits = {}
    for name in CASE_NAMES[1:]:
        _, _, missing = TOPOLOGIES[name]
        orbit = {
            tuple(sorted((a[x], b[y - 4]) for x, y in missing))
            for a in permutations(range(4)) for b in permutations(range(4, 9))
        }
        assert orbit <= remaining
        remaining -= orbit
        orbits[name] = len(orbit)
    assert not remaining
    return {"partition_sizes": sides, "deleted_edge_orbits": orbits}


def load_maps():
    structure_bytes = (HISTORY / "EYE_STRUCTURE.json").read_bytes()
    canonical_bytes = (HISTORY / "MAPS.json").read_bytes()
    structure, canonical = json.loads(structure_bytes), json.loads(canonical_bytes)
    assert structure["maps"] == len(structure["map_structure"]) == len(canonical) == 18
    maps = []
    for i, (row, saved) in enumerate(zip(structure["map_structure"], canonical)):
        assert row["id"] == saved["id"] == i and saved["i"] < saved["j"]
        arrows = set()
        for path in row["paths"]:
            arrows.update((path[k], path[k + 1]) for k in range(len(path) - 1))
        for cycle in row["cycles"]:
            arrows.update((x, cycle[(k + 1) % len(cycle)]) for k, x in enumerate(cycle))
        assert arrows == set(map(tuple, saved["arrows"]))
        assert len(arrows) == len(saved["arrows"]) == DOMAIN_SIZES[i]
        for side in zip(*arrows):
            assert len(set(side)) == len(arrows) and all(0 <= label < 83 for label in side)
        maps.append(tuple(sorted(arrows)))
    return maps, {
        "EYE_STRUCTURE.json": hashlib.sha256(structure_bytes).hexdigest(),
        "MAPS.json": hashlib.sha256(canonical_bytes).hexdigest(),
    }


def inverse_arrows(arrows):
    return tuple((y, x) for x, y in arrows)


def pair_certificate(maps):
    nonidentity = [next((x, y) for x, y in arrows if x != y) for arrows in maps]
    conflicts = []
    kinds = Counter()
    for a, b in combinations(range(len(maps)), 2):
        for reverse in (False, True):
            left = maps[a]
            right = inverse_arrows(maps[b]) if reverse else maps[b]
            candidates = []
            for side in (0, 1):
                first = {arrow[side]: arrow for arrow in left}
                other = {arrow[side]: arrow for arrow in right}
                for label in sorted(first.keys() & other.keys()):
                    if first[label] != other[label]:
                        candidates.append((side, first[label], other[label]))
            assert candidates, (a, b, reverse)
            side, first, second = min(candidates)
            assert first in left
            assert (second[::-1] if reverse else second) in maps[b]
            assert first[side] == second[side] and first[1 - side] != second[1 - side]
            kinds[("reverse" if reverse else "forward", side)] += 1
            conflicts.append({"maps": [a, b], "reverse_second": reverse, "collision_side": side,
                              "arrows_in_test_direction": [first, second]})
    for arrows, unequal in zip(maps, nonidentity):
        assert unequal in arrows and unequal[0] != unequal[1]
    return {"nonidentity": nonidentity, "conflicts": conflicts,
            "kinds": {f"{direction}_{side}": n for (direction, side), n in kinds.items()}}


def closure(size, charts, maps, pairs):
    """Traverse the explicit equality graph, retaining the actual conflict path."""
    graph = defaultdict(list)
    for index, (arrows, (a, b)) in enumerate(zip(maps, pairs)):
        for x, y in arrows:
            start, end = (a, x), (b, y)
            graph[start].append((end, index))
            graph[end].append((start, index))
    seen = set()
    groups = []
    for start in product(range(charts), range(size)):
        if start in seen:
            continue
        pending = deque([start])
        parent = {start: (None, None)}
        chart_vertex = {}
        while pending:
            vertex = pending.popleft()
            if vertex[0] in chart_vertex:
                other = chart_vertex[vertex[0]]

                def trace(end):
                    route = []
                    while end != start:
                        neighbor, index = parent[end]
                        route.append((end, neighbor, index))
                        end = neighbor
                    return route

                left, right = trace(vertex), trace(other)
                while left and right and left[-1] == right[-1]:
                    left.pop()
                    right.pop()
                path = left + [(y, x, i) for x, y, i in reversed(right)]
                replay_collision(maps, pairs, path)
                return None, path
            chart_vertex[vertex[0]] = vertex
            for neighbor, index in graph[vertex]:
                if neighbor not in parent:
                    parent[neighbor] = (vertex, index)
                    pending.append(neighbor)
        groups.append(tuple(parent))
        seen.update(parent)
    return groups, None


def replay_collision(maps, pairs, path):
    assert path[0][0][0] == path[-1][1][0] and path[0][0][1] != path[-1][1][1]
    assert all(x[1] == y[0] for x, y in zip(path, path[1:]))
    for (a, x), (b, y), index in path:
        pair = tuple(pairs[index])
        assert ((a, b) == pair and (x, y) in maps[index]) or (
            (b, a) == pair and (y, x) in maps[index]
        )


def verify_witness(size, left, right, edges, maps, witness):
    pairs, charts = witness["pairs"], witness["charts"]
    assert len(pairs) == len(maps)
    omitted = [i for i, pair in enumerate(pairs) if tuple(pair) == (-1, -1)]
    kept = [(arrows, pair) for i, (arrows, pair) in enumerate(zip(maps, pairs)) if i not in omitted]
    maps = [arrows for arrows, _ in kept]
    pairs = [pair for _, pair in kept]
    assert len(charts) == left + right
    assert sorted(tuple(sorted(pair)) for pair in pairs) == sorted(map(tuple, edges))
    checked = replay(size, maps, {"pairs": pairs, "charts": charts})
    groups, path = closure(size, left + right, maps, pairs)
    assert path is None and sum(map(len, groups)) == size * (left + right)
    assert all(len({charts[a][x] for a, x in group}) == 1 for group in groups)
    receipt = {"arrows": checked, "components": len(groups),
               "nonsingleton_components": sum(len(group) > 1 for group in groups)}
    if omitted:
        receipt["omitted_maps"] = omitted
    return receipt


def packet(size, left, right, edges, maps, cap, forced=None):
    lines = [f"{size} {left} {right} {len(maps)} {cap} {int(forced is not None)}"]
    lines += [f"{a} {b}" for a, b in edges]
    for arrows in maps:
        lines += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    if forced is not None:
        assert len(forced) == len(edges)
        lines.append(" ".join(map(str, forced)))
    return "\n".join(lines) + "\n"


def invoke(binary, data, timeout, extras=()):
    completed = subprocess.run([GENERATED / binary, *extras], input=data, text=True,
                               capture_output=True, check=True, timeout=timeout)
    return [json.loads(line) for line in completed.stdout.splitlines()]


def solve(size, left, right, edges, maps, cap, forced=None, catalog=None, repair_radius=None, repair_start=0):
    extra = len(maps) - len(edges)
    assert extra in (0, 1, 2, 3)
    modes = ("", "--subset", "--subset-two", "--subset-three")
    options = (catalog or "", modes[extra]) if extra else ((catalog,) if catalog else ())
    if repair_radius is not None:
        assert forced is not None and 0 <= repair_start <= repair_radius <= 7
        options = (catalog or "", modes[extra], str(repair_radius), str(repair_start))
    data = packet(size, left, right, edges, maps, cap, forced)
    result, = invoke("bipartite", data, cap + 60, options)
    if result["status"] == "SAT":
        result["replay"] = verify_witness(size, left, right, edges, maps, result["witness"])
    if catalog and result["catalog_complete"]:
        # The catalog auditor skips graph slots and receives all map directions.
        audit_data = packet(size, left, right, tuple(edges) + (edges[0],) * extra, maps, cap) if extra else data
        audit, = invoke("cycle_audit", audit_data, 60, (catalog,))
        assert audit["cases"] == result["local_cases"] and audit["viable"] == result["local_viable"]
        result["independent_catalog"] = audit
    return result


def direct_feasible(size, charts, edges, maps):
    """Existential oracle by direct permutations, plus matching over observed arrows."""
    alphabet = tuple(range(size))
    permutations_of_labels = list(permutations(alphabet))
    wanted = [(dict(arrows), dict(inverse_arrows(arrows))) for arrows in maps]

    def assign(domains, index, available):
        if index == len(domains):
            return True
        options = domains[index] & available
        while options:
            bit = options & -options
            if assign(domains, index + 1, available ^ bit):
                return True
            options ^= bit
        return False

    for rest in product(permutations_of_labels, repeat=charts - 1):
        chart = (alphabet,) + rest
        inverse = [tuple(q.index(x) for x in alphabet) for q in chart]
        domains = []
        for a, b in edges:
            expected = tuple(inverse[b][chart[a][x]] for x in alphabet)
            possible = 0
            for i, directions in enumerate(wanted):
                if any(all(expected[x] == y for x, y in arrows.items()) for arrows in directions):
                    possible |= 1 << i
            if not possible:
                break
            domains.append(possible)
        if len(domains) == len(edges) and assign(sorted(domains, key=lambda x: bin(x).count("1")),
                                                 0, (1 << len(maps)) - 1):
            return "SAT"
    return "UNSAT"


def oriented_slot_oracle(size, charts, edges, maps):
    """Second tiny oracle by labeled arrow components and direct color assignments."""
    for order in permutations(range(len(maps))):
        for reversals in product((False, True), repeat=len(maps)):
            pairs = [None] * len(maps)
            for i, (a, b), reverse in zip(order, edges, reversals):
                pairs[i] = (b, a) if reverse else (a, b)
            groups, conflict = closure(size, charts, maps, pairs)
            if conflict:
                continue
            used = [set() for _ in range(charts)]
            pending = []
            for group in groups:
                anchor = next((x for a, x in group if a == 0), None)
                if anchor is None:
                    pending.append(tuple(a for a, _ in group))
                else:
                    for a, _ in group:
                        used[a].add(anchor)
            pending.sort(key=lambda group: -len(group))

            def color(position):
                if position == len(pending):
                    return True
                group = pending[position]
                for label in range(size):
                    if any(label in used[a] for a in group):
                        continue
                    for a in group:
                        used[a].add(label)
                    if color(position + 1):
                        return True
                    for a in group:
                        used[a].remove(label)
                return False

            if color(0):
                return "SAT"
    return "UNSAT"


def planted(size, left, right, edges, sizes, seed):
    rng = random.Random(seed)
    alphabet = list(range(size))
    charts = [alphabet] + [rng.sample(alphabet, size) for _ in range(left + right - 1)]
    pairs = list(edges)
    rng.shuffle(pairs)
    pairs = [(b, a) if rng.getrandbits(1) else (a, b) for a, b in pairs]
    inverses = [{label: i for i, label in enumerate(chart)} for chart in charts]
    maps = [
        tuple(sorted((x, inverses[b][charts[a][x]]) for x in rng.sample(alphabet, length)))
        for (a, b), length in zip(pairs, sizes)
    ]
    supplied = {"pairs": pairs, "charts": charts}
    verify_witness(size, left, right, edges, maps, supplied)
    return maps, supplied


def anchor_rows(edges, pairs):
    locations = {tuple(sorted(pair)): 2 * i + int(pair[0] > pair[1]) for i, pair in enumerate(pairs)}
    return [locations[edge] if edge[0] < 2 else -1 for edge in edges]


def injections(size):
    for length in range(size + 1):
        for domain in combinations(range(size), length):
            for image in permutations(range(size), length):
                yield tuple(zip(domain, image))


def cycle_walk(size, maps):
    arrows = list(map(dict, maps))
    for chart, label in product(range(4), range(size)):
        x = label
        path = []
        for step in range(4):
            a = (chart + step) % 4
            y = arrows[a].get(x)
            if y is None:
                break
            path.append(((a, x), ((a + 1) % 4, y), a))
            x = y
        else:
            if x != label:
                return path
    return None


def tiny_tests():
    started = process_time()
    tiny = tuple(injections(2))
    walk = Counter()
    square_cycle = tuple((a, (a + 1) % 4) for a in range(4))
    for maps in product(tiny, repeat=4):
        _, expected = closure(2, 4, maps, square_cycle)
        result = cycle_walk(2, maps)
        assert bool(expected) == bool(result)
        if result:
            replay_collision(maps, square_cycle, result)
        walk["colliding" if result else "injective"] += 1
    rows = []
    for left, right in ((2, 2), (2, 3)):
        edges = complete_edges(left, right)
        rows.extend((2, left, right, edges, maps)
                    for maps in combinations_with_replacement(tiny, len(edges)))
    edges = complete_edges(2, 2)
    rows.extend((3, 2, 2, edges, maps) for maps in combinations_with_replacement(
        tuple(tuple(enumerate(p)) for p in permutations(range(3))), 4))
    rng = random.Random(106000)
    for i in range(40):
        left, right, edges = 2, 3, complete_edges(2, 3)
        if i < 20:
            maps, _ = planted(3, left, right, edges, [rng.randrange(1, 4) for _ in edges], 106100 + i)
        else:
            maps = [tuple(enumerate(rng.sample(range(3), 3))) for _ in edges]
        rows.append((3, left, right, edges, maps))

    expected = [direct_feasible(size, left + right, edges, maps)
                for size, left, right, edges, maps in rows]
    data = "".join(packet(*row, 2) for row in rows)
    received = invoke("bipartite", data, 120)
    assert len(received) == len(rows)
    counts = defaultdict(Counter)
    slot_oracle = 0
    for i, (row, status, result) in enumerate(zip(rows, expected, received)):
        size, left, right, edges, maps = row
        assert status == result["status"], (row, status, result)
        if status == "SAT":
            verify_witness(size, left, right, edges, maps, result["witness"])
        if right == 2 and i % 11 == 0:
            assert oriented_slot_oracle(size, left + right, edges, maps) == status
            slot_oracle += 1
        counts[f"{size}/K{left},{right}"][status] += 1

    edges = complete_edges(2, 2)
    conflict_maps = (((0, 0),), ((1, 0),), ((0, 0),), ((0, 0),))
    _, bad = closure(2, 4, conflict_maps, edges)
    assert bad and len(bad) == 4
    conflict = solve(2, 2, 2, edges, conflict_maps, 2, [0, 2, 4, 6],
                     GENERATED / "tiny_conflict.catalog")
    assert conflict["status"] == "UNSAT" and conflict["color_leaves"] == 0
    uncolorable = (((0, 0),), ((1, 0),), ((0, 1),), ((1, 0),))
    groups, fail = closure(2, 4, uncolorable, edges)
    assert not fail and sum(len(g) > 1 for g in groups) == 3
    assert all(set(a for a, _ in p) & set(a for a, _ in q)
               for p, q in combinations([g for g in groups if len(g) > 1], 2))
    color = solve(2, 2, 2, edges, uncolorable, 2, [0, 2, 4, 6],
                  GENERATED / "tiny_uncolorable.catalog")
    assert color["status"] == "UNSAT" and color["color_leaves"] == 1
    return {"cases": len(rows), "by_shape": counts, "explicit_slot_oracle": slot_oracle,
            "square_walk_vs_traversal": walk, "conflicting_square": conflict,
            "conflicting_square_arrows": conflict_maps, "collision_path": bad,
            "uncolorable": color, "uncolorable_arrows": uncolorable,
            "uncolorable_components": groups, "python_cpu_s": process_time() - started,
            "batch_native_cpu_s": sum(row["cpu_s"] for row in received)}


def run_controls():
    start, wall = utc(), perf_counter()
    toy = tiny_tests()
    save("tiny", toy)
    controls = {}
    for index, name in enumerate(CASE_NAMES, 1):
        left, right, edges = topology(name)
        seed = 106000 + index
        maps, supplied = planted(83, left, right, edges, DOMAIN_SIZES, seed)
        result = solve(83, left, right, edges, maps, 30, catalog=GENERATED / (name + ".plant_catalog"))
        assert result["status"] != "UNSAT", result
        controls[name] = {"seed": seed, "blind": result, "supplied_input_witness": supplied}
        if result["status"] == "UNKNOWN":
            anchor = anchor_rows(edges, supplied["pairs"])
            result = solve(83, left, right, edges, maps, 5, anchor)
            assert result["status"] == "SAT", result
            controls[name]["supplied_slab"] = result
        save("plants", controls)
    save("controls", {"started": start, "finished": utc(), "wall_s": perf_counter() - wall,
                      "topologies": verify_topologies(), "validated": list(controls)})


def verify_inputs():
    maps, hashes = load_maps()
    audit = pair_certificate(maps)
    audit.update({"hashes": hashes, "topologies": verify_topologies(),
                  "arrows": sum(map(len, maps)), "checked_at": utc()})
    save("input_audit", audit)


def run_eye(name):
    controls = json.loads((RESULTS / "controls.json").read_text())
    assert name in controls["validated"]
    maps, hashes = load_maps()
    audit = json.loads((RESULTS / "input_audit.json").read_text())
    assert hashes == audit["hashes"] and len(audit["conflicts"]) == 306
    left, right, edges = topology(name)
    start, wall = utc(), perf_counter()
    result = solve(83, left, right, edges, maps, 300, catalog=GENERATED / (name + ".eye_catalog"))
    result.update({"started": start, "finished": utc(), "wall_s": perf_counter() - wall,
                   "edges": edges, "hashes": hashes})
    save(name, result)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "audit", *CASE_NAMES))
    args = parser.parse_args()
    if args.stage == "controls":
        run_controls()
    elif args.stage == "audit":
        verify_inputs()
    else:
        run_eye(args.stage)


if __name__ == "__main__":
    main()
