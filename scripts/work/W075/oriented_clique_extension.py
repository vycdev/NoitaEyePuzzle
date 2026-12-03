"""Extend the certified K4 using oriented triangle constraints and arrow closure."""

import argparse
import json
import subprocess
from collections import Counter
from itertools import combinations, permutations, product
from time import process_time

from clique_extension import CORE, exact_triangles, graph_shapes, graph_triangles, synthetic
from construct import native
from run import load_eye, save
from seven import GENERATED
from triangles import RESULTS, TRIANGLE, catalog


class Capped(Exception):
    pass


def oriented_table(representatives):
    table = set()
    for maps, flips in representatives.items():
        for chart_permutation in permutations(range(3)):
            triangle = []
            for (a, b), index, flip in zip(TRIANGLE, maps, flips):
                x, y = chart_permutation[a], chart_permutation[b]
                triangle.append((tuple(sorted((x, y))), (index, flip ^ (x > y))))
            table.add(tuple(value for _, value in sorted(triangle)))
    return sorted(table)


def as_edge_map(rows):
    return {tuple(sorted((a, b))): (i, int(a > b)) for i, (a, b) in rows}


def consistent(maps, placement):
    adjacency = [[] for _ in range(9 * 83)]
    for (a, b), (index, flip) in placement.items():
        if flip:
            a, b = b, a
        for x, y in maps[index]:
            i, j = 83 * a + x, 83 * b + y
            adjacency[i].append(j)
            adjacency[j].append(i)
    seen = set()
    for i, links in enumerate(adjacency):
        if i in seen or not links:
            continue
        group = [i]
        seen.add(i)
        used = set()
        for vertex in group:
            chart = vertex // 83
            if chart in used:
                return False
            used.add(chart)
            for other in adjacency[vertex]:
                if other not in seen:
                    seen.add(other)
                    group.append(other)
    return True


def anchored_options(triangles, anchor, table):
    legal = {}
    fixed_ids = {index for index, _ in anchor.values()}
    for triangle in triangles:
        legal[triangle] = [row for row in table
                           if all(anchor[slot] == oriented if slot in anchor else oriented[0] not in fixed_ids
                                  for slot, oriented in zip(triangle, row))]
    return legal


def assignments(remaining, fixed, used, legal, deadline):
    if process_time() >= deadline:
        raise Capped
    if not remaining:
        yield fixed
        return
    best = None
    selected = None
    for i, triangle in enumerate(remaining):
        choices = [row for row in legal[triangle]
                   if all(fixed[slot] == oriented if slot in fixed else oriented[0] not in used
                          for slot, oriented in zip(triangle, row))]
        if not choices:
            return
        if best is None or len(choices) < len(best):
            best, selected = choices, i
    triangle = remaining[selected]
    other = remaining[:selected] + remaining[selected + 1:]
    for choice in best:
        new = dict(zip(triangle, choice))
        yield from assignments(other, {**fixed, **new}, used | {i for i, _ in choice}, legal, deadline)


def control():
    graph, maps, planted = synthetic()
    triples, _, _, _ = catalog(83, maps)
    table = set()
    for triple, signs in triples.items():
        for flips in signs:
            table.update(oriented_table({triple: flips}))
    true = as_edge_map(enumerate(planted["pairs"]))
    tris = graph_triangles(graph)
    assert all(tuple(true[edge] for edge in tri) in table for tri in tris)
    assert consistent(maps, true)
    fixed = {slot: true[slot] for slot in CORE}
    slot = CORE[0]
    wrong = dict(fixed)
    wrong[slot] = (fixed[slot][0], fixed[slot][1] ^ 1)
    assert any(tuple(wrong[edge] for edge in tri) not in table for tri in graph_triangles(set(CORE)))
    return {"true_triangles": len(tris), "single_core_flip_rejected": True}


def topology_native(labels, maps, cases, seconds):
    settings = [f"{labels} {len(maps)} {len(cases)} {seconds}"]
    for arrows in maps:
        settings += [str(len(arrows))] + [f"{x} {y}" for x, y in arrows]
    for graph, anchors in cases:
        settings.extend(f"{a} {b}" for a, b in graph)
        settings.append(str(len(anchors)))
        settings.extend(f"{m} {a} {b}" for m, a, b in anchors)
    output = subprocess.run([GENERATED / "topology_refill"], input="\n".join(settings) + "\n", text=True,
                            capture_output=True, check=True, timeout=seconds + 60)
    return json.loads(output.stdout)


def independent_refill(maps, table, cases):
    slot_order = tuple(combinations(range(3), 2))
    allowed = set(table)
    tested = 0
    for indices in combinations(range(len(maps)), 3):
        for order in permutations(indices):
            for flips in product((0, 1), repeat=3):
                physical = tuple(zip(order, flips))
                assert consistent(maps, dict(zip(slot_order, physical))) == (physical in allowed)
                tested += 1
    assert tested == 39168
    negative = topology_native(4, [[(0, 0)], [(0, 0)], [(0, 1)]],
                               [(slot_order, [(0, 0, 1), (1, 1, 2), (2, 0, 2)])], 1)
    assert negative["status"] == "EXHAUSTED"

    graph, planted_maps, planted = synthetic()
    given = [(i, a, b) for i, (a, b) in enumerate(planted["pairs"])][:12]
    positive = topology_native(83, planted_maps, [(sorted(graph), given)], 10)
    assert positive["status"] == "OPEN" and consistent(planted_maps, as_edge_map(enumerate(positive["pairs"])))
    colored = native(9, planted_maps, 1, positive["pairs"])
    assert colored["status"] == "SAT" and colored["replayed_arrows"] == 440

    result = topology_native(83, maps, sorted(cases), 80)
    controls = {"direct_orientation_checks": tested, "negative": negative, "positive": positive,
                "positive_colored": colored["replayed_arrows"]}
    if result["status"] == "OPEN":
        assert consistent(maps, as_edge_map(enumerate(result["pairs"])))
        result["completion"] = native(9, maps, 5, result["pairs"])
    return controls, result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    modes = parser.add_mutually_exclusive_group()
    modes.add_argument("--exhaust", action="store_true")
    modes.add_argument("--topology-replay", action="store_true")
    args = parser.parse_args()
    start = process_time()
    checked_control = control()
    maps, hashes = load_eye()
    clique = json.loads((RESULTS / "four_chart_cliques.json").read_text())["rows"][0]
    anchor = as_edge_map(zip(clique["maps"], clique["witness"]["pairs"]))
    core = {edge: index for edge, (index, _) in anchor.items()}
    baselines = json.loads((RESULTS / "triangles.json").read_text())
    allowed = {tuple(row["maps"]) for row in baselines["triples"]}
    allowed_signs = {tuple(row["maps"]): row["flipped"][0] for row in baselines["triples"]}
    assert all(len(row["flipped"]) == 1 for row in baselines["triples"])
    table = oriented_table(allowed_signs)
    expected_core = tuple(anchor[edge][1] for edge in CORE)
    core_orientation_checks = []
    for direction in product((0, 1), repeat=6):
        trial = {edge: (core[edge], flip) for edge, flip in zip(CORE, direction)}
        if all(tuple(trial[edge] for edge in tri) in table for tri in graph_triangles(set(CORE))):
            core_orientation_checks.append(direction)
    assert core_orientation_checks == [expected_core]

    capacities = sorted(baselines["capacities_by_map"])
    packing_limit = len(json.loads((RESULTS / "triangle_replay.json").read_text())["largest_packing"])
    expected = json.loads((RESULTS / "clique_extension.json").read_text())["counts"]["survived"]
    counts = Counter()
    distinct = set()
    graph_cases = set()
    sample = []
    best_size = 0
    eye_start = process_time()
    deadline = eye_start + 120
    capped = False
    try:
        for graph in graph_shapes(core, allowed):
            if process_time() >= deadline:
                raise Capped
            tris = graph_triangles(graph)
            if len(tris) > packing_limit:
                continue
            incidence = Counter(edge for triangle in tris for edge in triangle)
            if any(degree > supply for degree, supply in zip(sorted(incidence[edge] for edge in graph), capacities)):
                continue
            outside = tuple(tri for tri in tris if any(edge not in core for edge in tri))
            if exact_triangles(outside, core, allowed) is None:
                continue
            counts["unordered_survived"] += 1
            legal = anchored_options(outside, anchor, table)
            if any(not choices for choices in legal.values()):
                continue
            valid_orientation = valid_equalities = False
            for candidate in assignments(outside, anchor, set(core.values()), legal, deadline):
                valid_orientation = True
                counts["oriented_assignments"] += 1
                if not consistent(maps, candidate):
                    continue
                valid_equalities = True
                counts["collision_free_assignments"] += 1
                pairs = tuple(sorted((i, b if flip else a, a if flip else b)
                                     for (a, b), (i, flip) in candidate.items()))
                if args.topology_replay:
                    graph_cases.add((tuple(sorted(graph)), pairs))
                if pairs in distinct:
                    continue
                distinct.add(pairs)
                if len(pairs) > best_size:
                    sample = []
                    best_size = len(pairs)
                if len(pairs) == best_size and len(sample) < 12:
                    sample.append(pairs)
            counts["shapes_with_orientation"] += valid_orientation
            counts["shapes_with_collision_free_assignment"] += valid_equalities
    except Capped:
        capped = True
    if not capped:
        assert counts["unordered_survived"] == expected

    counts["distinct_collision_free_assignments"] = len(distinct)
    receipt = {"input_sha256": hashes, "control": checked_control, "counts": dict(counts),
               "capped": capped, "eye_cpu_s": process_time() - eye_start, "fullest_anchor_size": best_size,
               "completion_trials": []}
    if args.topology_replay:
        ordinary = json.loads((RESULTS / "oriented_clique_extension.json").read_text())
        assert not capped and receipt["counts"] == ordinary["counts"] and len(graph_cases) == 5574
        controls, result = independent_refill(maps, table, graph_cases)
        save("clique_topology_replay.json", {"input_sha256": hashes, "case_count": len(graph_cases),
                                           "counts": dict(counts), "enumeration_cpu_s": receipt["eye_cpu_s"],
                                           "controls": controls, "eye": result,
                                           "python_cpu_s": process_time() - start})
        print("Independent fixed-topology refill", result)
        return
    remaining_budget = 60.0
    per_trial = 5
    filename = "oriented_clique_extension.json"
    if args.exhaust:
        expected = json.loads((RESULTS / filename).read_text())
        assert not capped and receipt["counts"] == expected["counts"] and len(distinct) == 428
        sample = sorted(distinct, key=lambda anchor: (-len(anchor), anchor))
        receipt["all_anchors"] = sample
        remaining_budget = 160.0
        per_trial = 2
        filename = "clique_anchor_exhaustion.json"

    for pairs in sample:
        if remaining_budget <= 0:
            break
        renamed = {v: i for i, v in enumerate(sorted({a for _, a, _ in pairs} | {b for _, _, b in pairs}))}
        fixed = [None] * len(maps)
        for i, a, b in pairs:
            fixed[i] = (renamed[a], renamed[b])
        row = native(9, maps, min(per_trial, remaining_budget), anchors=fixed)
        remaining_budget -= row["cpu_s"]
        if args.exhaust and row["status"] != "SAT":
            del row["deepest_collision_free_assignment"]
            receipt["completion_trials"].append(row)
        else:
            receipt["completion_trials"].append({"fixed": fixed, **row})
        if row["status"] == "SAT":
            break
    receipt["python_cpu_s"] = process_time() - start
    save(filename, receipt)
    outcomes = Counter(row["status"] for row in receipt["completion_trials"])
    print(dict(counts), "cap", capped, "best anchor", best_size,
          "refills", dict(outcomes), "CPU used", sum(row["cpu_s"] for row in receipt["completion_trials"]))


if __name__ == "__main__":
    main()
