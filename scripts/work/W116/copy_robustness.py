#!/usr/bin/env python3
"""Bound the number of registered copy cells that must be withdrawn."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from random import Random
from time import process_time

import graph
import main
import replay


N = main.N


def count_bits(value):
    return bin(value).count("1")


def bits(value):
    while value:
        bit = value & -value
        yield bit
        value ^= bit


def physical_masks(pairs):
    points = tuple(sorted({point for a, b, _ in pairs for point in (a, b)}))
    labels = {p: 1 << i for i, p in enumerate(points)}
    return points, {i: labels[a] | labels[b] for i, (a, b, _) in enumerate(pairs)}


def proof_footprint(proof, by_edge):
    vertices = 0
    for i, sign in proof["steps"]:
        assert sign in (-1, 1)
        vertices |= by_edge[i]
    return vertices


def short_certificates(edges, physical, by_edge, modulus):
    neighbors = defaultdict(list)
    for i, e in edges.items():
        neighbors[e.source].append((e.target, e.delta, i, 1))
        neighbors[e.target].append((e.source, -e.delta, i, -1))
    candidates = {}

    def extend(start, end, steps, used_edges, footprint, total):
        if steps:
            kind = "CYCLE" if start == end and total % modulus else "COLLISION" if (
                start != end and total % modulus == 0) else None
            if kind:
                if footprint not in candidates:
                    proof = {"kind": kind, "start": start, "end": end, "steps": steps}
                    assert replay.check_certificate(proof, physical, modulus) == total
                    assert proof_footprint(proof, by_edge) == footprint
                    candidates[footprint] = {**proof, "sum": total}
                return
        if len(steps) >= 4:
            return
        for other, offset, i, sign in neighbors[end]:
            if i not in used_edges:
                extend(start, other, (*steps, (i, sign)), used_edges | {i}, footprint | by_edge[i], total + offset)

    for start in sorted(neighbors):
        extend(start, start, (), set(), 0, 0)
    minimal = {}
    for mask in sorted(candidates, key=lambda value: (count_bits(value), value)):
        if not any(mask & prior == prior for prior in minimal):
            minimal[mask] = candidates[mask]
    return minimal


def disjoint_proofs(masks):
    used, pack = 0, []
    for mask in sorted(masks, key=lambda value: (count_bits(value), value)):
        if not mask & used:
            pack.append(mask)
            used |= mask
    assert count_bits(used) == sum(map(count_bits, pack))
    return pack


def hitting_candidate(masks, cap, deadline, *, replay_order=False):
    """Decide existence of a hitting set of size at most cap by exact branching."""
    memo = set()
    nodes = 0

    def solve(left, budget):
        nonlocal nodes
        nodes += 1
        if (nodes & 63) == 1 and process_time() >= deadline:
            raise TimeoutError("hitting-set cap")
        if not left:
            return 0
        state = (left, budget)
        if budget == 0 or state in memo:
            return None
        if not replay_order and len(disjoint_proofs(left)) > budget:
            return None
        if replay_order:
            pivot = max(left, key=lambda value: (count_bits(value), value))
            choices = tuple(bits(pivot))[::-1]
        else:
            pivot = min(left, key=lambda value: (count_bits(value), value))
            choices = sorted(bits(pivot), key=lambda bit: (-sum(bool(v & bit) for v in left), bit))
        for bit in choices:
            reduced = tuple(value for value in left if not value & bit)
            tail = solve(reduced, budget - 1)
            if tail is not None:
                return bit | tail
        memo.add(state)
        return None

    masks = tuple(sorted(masks))
    try:
        result = solve(masks, cap)
    except TimeoutError:
        return "CAP", None, nodes
    if result is None:
        return "UNSAT", None, nodes
    assert count_bits(result) <= cap and all(result & value for value in masks)
    return "SAT", result, nodes


def retained(edges, by_edge, withdrawn):
    return [edge for i, edge in edges.items() if not (by_edge[i] & withdrawn)]


def remainder_status(edges, physical, by_edge, withdrawn, modulus, deadline):
    current = retained(edges, by_edge, withdrawn)
    cert, groups = graph.traverse(current, modulus)
    if cert:
        total = replay.check_certificate(cert, physical, modulus)
        assert graph.union_status(current, modulus) == cert["kind"]
        footprint = proof_footprint(cert, by_edge)
        assert footprint & withdrawn == 0
        return "CONFLICT", (footprint, {**cert, "sum": total}), current
    assert graph.union_status(current, modulus) == "LOCAL_OK"
    placement = graph.pack(groups, modulus, deadline)
    if placement["status"] == "SAT":
        graph.check_coordinates(current, placement["coordinates"], modulus)
        assert all((placement["coordinates"][physical[e.index][1]] -
                    placement["coordinates"][physical[e.index][0]] - physical[e.index][2]) % modulus == 0
                   for e in current)
    elif placement["status"] == "UNSAT":
        independent = graph.pack(groups, modulus, deadline, literal=True)
        assert independent["status"] in {"UNSAT", "CAP"}
        if independent["status"] == "CAP":
            placement["status"] = "CAP"
    return placement["status"], placement, current


def greedy_upper(edges, physical, by_edge, modulus, deadline):
    withdrawn = 0
    while True:
        status, result, remainder = remainder_status(edges, physical, by_edge, withdrawn, modulus, deadline)
        if status == "SAT":
            return withdrawn, result
        if status == "CAP":
            break
        if status == "CONFLICT":
            eligible = result[0]
        else:
            eligible = 0
            for edge in remainder:
                eligible |= by_edge[edge.index]
        withdrawal = min(bits(eligible), key=lambda bit: (-sum(bool(by_edge[e.index] & bit) for e in remainder), bit))
        withdrawn |= withdrawal
    for value in by_edge.values():
        withdrawn |= value
    assert not retained(edges, by_edge, withdrawn)
    return withdrawn, {"status": "SAT", "coordinates": {}}


def refine(edges, physical, by_edge, initial, modulus, seconds):
    start = process_time()
    deadline = start + seconds
    known = initial.copy()
    pack = disjoint_proofs(known)
    cut, placement = greedy_upper(edges, physical, by_edge, modulus, deadline)
    lower, upper = len(pack), count_bits(cut)
    trace = []
    cap = False
    while lower < upper:
        state, candidate, nodes = hitting_candidate(known, lower, deadline)
        if state == "UNSAT":
            check, _, replay_nodes = hitting_candidate(known, lower, deadline, replay_order=True)
            trace.append({"target": lower, "status": state, "nodes": nodes,
                          "replay": check, "replay_nodes": replay_nodes, "constraints": len(known)})
            if check == "UNSAT":
                lower += 1
                continue
            assert check == "CAP"
            cap = True
            break
        if state == "CAP":
            cap = True
            break
        status, result, remainder = remainder_status(edges, physical, by_edge, candidate, modulus, deadline)
        if status == "SAT":
            cut, placement = candidate, result
            upper = count_bits(cut)
            break
        if status != "CONFLICT":
            cap = status == "CAP"
            break
        footprint, proof = result
        assert footprint not in known and not candidate & footprint
        known[footprint] = proof
        trace.append({"target": lower, "status": "ADDED_CERT", "nodes": nodes, "footprint": footprint})
        if process_time() >= deadline:
            cap = True
            break
    return {"lower": lower, "upper": upper, "withdrawn": cut, "placement": placement,
            "disjoint": pack, "initial_certificates": len(initial), "all_certificates": known,
            "trace": trace, "cap": cap, "cpu_s": process_time() - start}


def tiny():
    rng = Random("W116/F/tiny")
    chart_menu = tuple(permutations(range(5), 4))
    categories = Counter()
    for i in range(96):
        picks = rng.sample(list(combinations(range(6), 2)), rng.randrange(3, 10))
        edge_bits = {j: (1 << a) | (1 << b) for j, (a, b) in enumerate(picks)}
        edges = {j: graph.Edge(j, rng.randrange(4), rng.randrange(4), rng.randrange(5)) for j in edge_bits}
        physical = {j: (e.source, e.target, e.delta) for j, e in edges.items()}
        exact = 6
        for withdraw in range(1 << 6):
            rest = retained(edges, edge_bits, withdraw)
            if any(all((chart[e.target] - chart[e.source]) % 5 == e.delta for e in rest) for chart in chart_menu):
                exact = min(exact, count_bits(withdraw))
        initial = short_certificates(edges, physical, edge_bits, 5)
        result = refine(edges, physical, edge_bits, initial, 5, 5)
        assert result["lower"] <= exact <= result["upper"]
        for budget in range(6):
            expected = any(count_bits(mask) <= budget and all(mask & clause for clause in initial)
                           for mask in range(1 << 6))
            for replay_order in (False, True):
                status, _, _ = hitting_candidate(initial, budget, float("inf"), replay_order=replay_order)
                assert (status == "SAT") == expected
        categories["packets"] += 1
        categories["literally_enumerated_withdrawals"] += 64
        categories["exact_bounds"] += result["lower"] == result["upper"]
    return dict(categories)


def relabeled(bodies, seed):
    rng = Random(seed)
    packet = []
    for body in bodies:
        fixed = set(body[:24])
        free = sorted(set(range(N)) - fixed)
        chart = {**dict(zip(free, rng.sample(free, len(free)))), **{c: c for c in fixed}}
        output = tuple(chart[c] for c in body)
        assert output[:24] == body[:24] and len(set(chart.values())) == N
        assert sorted(Counter(output).values()) == sorted(Counter(body).values())
        packet.append(output)
    return tuple(packet)


def calibrate_relabel(pairs, regmap, by_edge, bodies):
    records = []
    for draw in range(39):
        body = relabeled(bodies, f"W116/F/relabel/{draw}")
        result = []
        for s in range(5):
            primary = main.edge_table(pairs, body, main.clock_for(s))
            independent = replay.equation_inputs(pairs, body, main.stepped_for(s), regmap)
            certs = short_certificates(primary, independent, by_edge, N)
            contradiction = graph.union_status(list(primary.values()), N)
            if certs:
                assert contradiction != "LOCAL_OK"
            result.append({"lower": len(disjoint_proofs(certs)), "graph": contradiction})
        records.append(result)
    return records


def localization(pairs, regmap, tables, copies):
    all_tags = sorted({tag for _, _, tags in pairs for tag in tags})
    exams = []
    for width in (1, 2):
        for candidate in combinations(all_tags, width):
            status, proofs = [], []
            for primary, independent in zip(tables, copies):
                ids = {i for i in primary if any(tag in pairs[i][2] for tag in candidate)}
                eq = [primary[i] for i in sorted(ids)]
                verdict = main.grading(eq, {i: independent[i] for i in ids}, [0], attempt_placement=False)
                status.append(verdict["status"])
                proofs.append(verdict.get("proof"))
            exams.append({"cores": candidate, "status": status, "proofs": proofs})
    return exams


def run():
    start = process_time()
    atlas, pairs, _, regmap, _ = main.load_geometry()
    points, by_edge = physical_masks(pairs)
    controls = tiny()
    raw, bodies, physical = main.load_eye()
    relabel_controls = calibrate_relabel(pairs, regmap, by_edge, bodies)
    tables, replicas = [], []
    for offset in range(5):
        primary = main.edge_table(pairs, bodies, main.clock_for(offset))
        independent = replay.equation_inputs(pairs, physical, main.stepped_for(offset), regmap)
        assert all(primary == main.edge_table(pairs, bodies, main.clock_for(offset + k * 5)) for k in (1, 2))
        assert all(independent == replay.equation_inputs(pairs, physical, main.stepped_for(offset + k * 5), regmap)
                   for k in (1, 2))
        tables.append(primary)
        replicas.append(independent)
    local = localization(pairs, regmap, tables, replicas)
    results = []
    for offset, (edges, independent) in enumerate(zip(tables, replicas)):
        certs = short_certificates(edges, independent, by_edge, N)
        result = refine(edges, independent, by_edge, certs, N, 60)
        cut = [point for i, point in enumerate(points) if result["withdrawn"] & (1 << i)]
        results.append({"offset": offset, "cut_cells": cut, **result})
        print(f"copy robustness offset {offset}: [{result['lower']}, {result['upper']}]; {result['cpu_s']:.3f} CPU s",
              flush=True)
    main.dump("copy_robustness.json", {"controls": controls, "label_shuffle_controls": relabel_controls,
                                     "core_checks": local, "physical_mask_cells": points, "phases": results,
                                     "atlas_sha256": main.digest(atlas),
                                     "input_sha256": {path: main.digest(data) for path, data in raw.items()},
                                     "code_sha256": main.digest(main.Path(__file__).read_bytes()),
                                     "cpu_s": process_time() - start})


if __name__ == "__main__":
    run()
