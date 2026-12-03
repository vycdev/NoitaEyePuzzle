"""Verify W033 eligibility and closure independently with an undirected graph."""

import json
import signal
import sys
from collections import defaultdict, deque
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "W018"))
from hidden_trifid import make_plant
from replay_closure import connected_components, wire_by_source_slot


TRUE_PERIODS = (3, 5, 7)
PERMUTED_PERIODS = ((3, 7, 5), (5, 3, 7), (5, 7, 3), (7, 3, 5), (7, 5, 3))
AXES = range(3)
LABELS = range(83)
STAGES = ("training", "combined")


def reencode(row, period, chart):
    label_of = {cell: label for label, cell in enumerate(chart)}
    labels = []
    for start in range(0, 26, period):
        width = min(period, 26 - start)
        for output in range(width):
            cell = []
            for component in AXES:
                axis, offset = divmod(3 * output + component, width)
                cell.append(row[start + offset][axis])
            labels.append(label_of[tuple(cell)])
    return tuple(labels)


def graph(edge_sets):
    neighbors = {slot: set() for slot in product(LABELS, AXES)}
    for edges in edge_sets:
        for a, b in edges:
            neighbors[a].add(b)
            neighbors[b].add(a)
    return neighbors


def verify_constraints(record, rows, chart, periods, shift):
    assert tuple(record["periods"]) == periods and record["shift"] == shift
    wires = [wire_by_source_slot(row, period) for row, period in zip(rows, periods)]
    decoded = []
    for wire in wires:
        values = {source_slot: chart[label][axis] for source_slot, (label, axis) in wire.items()}
        decoded.append(tuple(tuple(values[pos, axis] for axis in AXES) for pos in range(26)))
    edge_sets = []
    mismatches = []
    for right, start in ((1, 0), (2, 12)):
        edges = set()
        count = 0
        for offset in range(12):
            i = start + offset
            j = start + (offset + shift) % 12
            count += decoded[0][i] != decoded[right][j]
            for axis in AXES:
                edges.add(tuple(sorted((wires[0][i, axis], wires[right][j, axis]))))
        edge_sets.append(edges)
        mismatches.append(count)

    neighbors = graph(edge_sets)
    direct = [[a, b] for a, b in combinations(LABELS, 2)
              if all((b, axis) in neighbors[a, axis] for axis in AXES)]
    assert record["known_chart_mismatches"] == mismatches
    assert record["all_direct_pairs"] == direct
    return tuple(decoded), edge_sets, all(mismatches), bool(direct)


def verify_stages(record, edge_sets):
    for end, stage in enumerate(STAGES, start=1):
        components = connected_components(graph(edge_sets[:end]))
        groups = defaultdict(list)
        for label in LABELS:
            key = tuple(components[label, axis] for axis in AXES)
            groups[key].append(label)
        pairs = sorted(list(pair) for labels in groups.values() for pair in combinations(labels, 2))
        expected = {"classes": len(set(components.values())), "colliding_labels": pairs,
                    "rejected": bool(pairs)}
        assert record["stages"][stage] == expected


def shortest_path(neighbors, start, end):
    parents = {start: None}
    pending = deque([start])
    while end not in parents:
        current = pending.popleft()
        for node in sorted(neighbors[current]):
            if node not in parents:
                parents[node] = current
                pending.append(node)
    path = [end]
    while path[-1] != start:
        path.append(parents[path[-1]])
    return path[::-1]


def witness(seed, index, rival, edge_sets):
    a, b = rival["stages"]["combined"]["colliding_labels"][0]
    neighbors = graph(edge_sets)
    training_rejected = rival["stages"]["training"]["rejected"]
    paths = []
    for axis in AXES:
        nodes = shortest_path(neighbors, (a, axis), (b, axis))
        edges = [tuple(sorted(pair)) for pair in zip(nodes, nodes[1:])]
        paths.append({"nodes": nodes, "edge_windows": [
            [window for window, span in enumerate(edge_sets, start=1) if edge in span]
            for edge in edges]})
    assert any(len(path["nodes"]) > 2 for path in paths)
    if not training_rejected:
        assert any(windows == [2] for path in paths for windows in path["edge_windows"])
    return {"seed": seed, "menu_index": index, "periods": rival["periods"], "shift": rival["shift"],
            "training_rejected": training_rejected, "colliding_pair": [a, b], "paths": paths}


def replay_packet(case, seed, menu):
    assert case["seed"] == seed
    source, chart, regenerated = make_plant(seed)
    rows = tuple(map(tuple, case["ciphertext"]))
    assert len(rows) == 3 and all(len(row) == 26 for row in rows)
    assert rows == regenerated
    assert len(chart) == len(set(chart)) == len(LABELS)
    assert all(len(cell) == 3 and all(0 <= digit < 5 for digit in cell) for cell in chart)
    assert len(set().union(*map(set, source))) <= 27
    assert len(set().union(*map(set, rows))) == case["occupied_labels"]
    assert tuple(reencode(row, period, chart) for row, period in zip(source, TRUE_PERIODS)) == rows

    true = case["true"]
    decoded, edges, _, direct = verify_constraints(true, rows, chart, TRUE_PERIODS, 0)
    assert decoded == source and true["known_chart_matches_source"]
    assert true["known_chart_mismatches"] == [0, 0] and not direct
    verify_stages(true, edges)

    counts = dict.fromkeys(("invalid_in_both_spans", "with_direct_pairs", "eligible", "graded",
                            "rejected_training", "rejected_combined", "newly_rejected_combined"), 0)
    counts["true_retained"] = all(not true["stages"][stage]["rejected"] for stage in STAGES)
    witnesses = []
    assert len(case["rivals"]) == len(menu)
    for index, (rival, (periods, shift)) in enumerate(zip(case["rivals"], menu), start=1):
        _, edges, invalid_in_both_spans, direct = verify_constraints(rival, rows, chart, periods, shift)
        eligible = invalid_in_both_spans and not direct
        counts["invalid_in_both_spans"] += invalid_in_both_spans
        counts["with_direct_pairs"] += direct
        counts["eligible"] += eligible
        graded = eligible and counts["eligible"] <= 2
        assert rival["eligible"] == eligible and ("stages" in rival) == graded
        if graded:
            verify_stages(rival, edges)
            counts["graded"] += 1
            training = rival["stages"]["training"]["rejected"]
            combined = rival["stages"]["combined"]["rejected"]
            counts["rejected_training"] += training
            counts["rejected_combined"] += combined
            counts["newly_rejected_combined"] += combined and not training
            if combined:
                witnesses.append((seed, index, rival, edges))
    return {"seed": seed, **counts}, witnesses


def main():
    signal.alarm(300)
    started = perf_counter()
    root = Path(__file__).resolve().parents[3]
    receipt = json.loads((root / "results/work/W033/closure.json").read_text(encoding="utf-8"))
    menu = [(periods, 0) for periods in PERMUTED_PERIODS]
    menu.extend((TRUE_PERIODS, shift) for shift in range(1, 12))
    assert len(receipt["cases"]) == 8
    packets = []
    witnesses = []
    for seed, case in enumerate(receipt["cases"], start=202612030330):
        counts, examples = replay_packet(case, seed, menu)
        packets.append(counts)
        witnesses.extend(examples)

    true_retained = sum(packet["true_retained"] for packet in packets)
    coverage = sum(packet["graded"] == 2 for packet in packets)
    rejected = sum(packet["rejected_combined"] > 0 for packet in packets)
    verdict = "UNCLEAR"
    if true_retained == coverage == len(packets):
        if rejected >= 6:
            verdict = "SIGNAL"
        elif rejected == 0:
            verdict = "NOTHING"
    example = None
    if witnesses:
        first = min(witnesses, key=lambda args: args[2]["stages"]["training"]["rejected"])
        example = witness(*first)
    print(json.dumps({"verdict": verdict, "true_retained": true_retained,
                      "packets_with_two_eligible_rivals": coverage,
                      "packets_with_combined_rejection": rejected,
                      "packets_with_new_combined_rejection": sum(
                          p["newly_rejected_combined"] > 0 for p in packets),
                      "plant_positions_replayed": len(packets) * 3 * 26,
                      "rival_eligibility_checks": len(packets) * len(menu),
                      "stages_replayed": 2 * sum(1 + p["graded"] for p in packets),
                      "packets": packets, "collision_witness": example,
                      "runtime_seconds": perf_counter() - started}, indent=2, allow_nan=False))


if __name__ == "__main__":
    main()
