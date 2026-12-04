"""Certify how many complete profiles can share one unspecified rank chart."""

import json
import operator
import random
from collections import Counter
from functools import reduce
from itertools import combinations, permutations
from time import perf_counter

import chart_capacity as proof
import replay
import trial


SEED = 20261203289


def vertex_mask(vertices):
    return sum(1 << vertex for vertex in vertices)


def degree_prefix_shortage(domains):
    union = 0
    prefix = []
    order = sorted(range(len(domains)), key=lambda index: bin(domains[index]).count("1"))
    for vertex in order:
        prefix.append(vertex)
        union |= domains[vertex]
        if len(prefix) >= 4 and bin(union).count("1") < len(prefix):
            return tuple(prefix), proof.indices(union, len(domains))
    return None


def checked_shortage(graph, independently_rebuilt):
    small = proof.hall_checks(graph, independently_rebuilt)
    for side in ("glyph", "rank"):
        if side in small:
            sealed = small[side]
            return side, sealed["vertices"], sealed["eligible"]
    for side, masks in (("glyph", graph), ("rank", proof.transpose(graph))):
        witness = degree_prefix_shortage(masks)
        if witness is None:
            continue
        vertices, eligible = witness
        if side == "glyph":
            replayed = tuple(rank for rank in range(len(graph))
                             if any(independently_rebuilt[glyph] & (1 << rank) for glyph in vertices))
        else:
            tested_ranks = vertex_mask(vertices)
            replayed = tuple(glyph for glyph, row in enumerate(independently_rebuilt) if row & tested_ranks)
        assert replayed == eligible and len(eligible) < len(vertices)
        return side, vertices, eligible
    return None


def evaluate(scopes, graph_for, rng, maximum):
    layers = []
    lower, upper = 0, 0
    for size in range(maximum, 0, -1):
        counts = Counter()
        rows = []
        for scope in combinations(range(scopes), size):
            seed = rng.getrandbits(64)
            graph, independent = graph_for(scope)
            witness = checked_shortage(graph, independent)
            if witness is None:
                dets, success = proof.algebra_check(graph, seed)
                outcome = "compatible" if success else "unknown"
                certificate = [seed, dets]
            else:
                side, tested, neighbours = witness
                outcome = "impossible"
                certificate = [side, vertex_mask(tested), vertex_mask(neighbours)]
            counts[outcome] += 1
            rows.append([vertex_mask(scope), outcome, certificate])
        layers.append({"size": size, "totals": dict(counts), "subsets": rows})
        if counts["unknown"]:
            upper = max(upper, size)
        if counts["compatible"]:
            lower = size
            upper = max(upper, size)
            break
    return lower, upper, layers


def add_domains(instances, scope):
    return tuple(reduce(operator.and_, rows) for rows in zip(*(instances[index] for index in scope)))


def calibrate():
    rng = random.Random(SEED)
    feasible = Counter()
    chart_candidates = tuple(permutations(range(6)))
    for i in range(24):
        chart = rng.sample(range(6), 6)
        instances = [[sum(1 << rank for rank in range(6) if rng.randrange(3)) for _ in range(6)]
                     for _ in range(6)]
        if i % 6 >= 3:
            for graph in instances:
                for glyph, rank in enumerate(chart):
                    graph[glyph] |= 1 << rank

        def build(scope):
            return add_domains(instances, scope), tuple(
                sum(1 << rank for rank in range(6) if all(instances[j][g] & (1 << rank) for j in scope))
                for g in range(6)
            )

        truth = 0
        for size in range(1, 7):
            for scope in combinations(range(6), size):
                graph, check = build(scope)
                assert graph == check
                if any(all(mask & (1 << rank) for mask, rank in zip(graph, order)) for order in chart_candidates):
                    truth = size
        lower, upper, layers = evaluate(6, build, rng, maximum=6)
        assert lower <= truth <= upper
        assert lower == truth
        for layer in layers:
            for subset_mask, decision, _ in layer["subsets"]:
                graph, _ = build(proof.indices(subset_mask, 6))
                exact = any(all(mask & (1 << rank) for mask, rank in zip(graph, order)) for order in chart_candidates)
                assert decision == "unknown" or (decision == "compatible") == exact
        feasible[truth] += 1
    return {"exhaustive_collections": 24, "max_compatible_histogram": dict(sorted(feasible.items()))}


def costs(bodies, physical, setting):
    counts = [Counter() for _ in range(proof.FIELD)]
    for body in bodies:
        for glyph, stamp in zip(body, proof.site_stamps(body, setting)):
            counts[glyph][stamp] += 1
    matrix = tuple(tuple(sum(n for stamp, n in by_glyph.items() if not (proof.TRANSLATED[stamp] & (1 << rank)))
                         for rank in range(proof.FIELD)) for by_glyph in counts)
    rank_first = [[0] * proof.FIELD for _ in range(proof.FIELD)]
    for row in physical:
        for glyph, stamp in zip(row, proof.physical_stamps(row, setting)):
            for rank in range(proof.FIELD):
                rank_first[rank][glyph] += (rank - stamp) % proof.FIELD not in proof.PALETTE
    assert tuple(zip(*matrix)) == tuple(map(tuple, rank_first))
    return matrix, tuple(map(tuple, rank_first))


def two_reductions(matrix):
    first = tuple(map(min, matrix))
    second = tuple(min(row[col] - floor for row, floor in zip(matrix, first)) for col in range(len(matrix)))
    return first, second


def verify_reductions(row_floors, col_floors, matrix_transposed):
    for row, allowance in zip(zip(*matrix_transposed), row_floors):
        assert min(row) == allowance
    for col, allowance in zip(matrix_transposed, col_floors):
        assert all(cell >= floor + allowance for cell, floor in zip(col, row_floors))
        assert any(cell == floor + allowance for cell, floor in zip(col, row_floors))
    return sum(row_floors) + sum(col_floors)


def minimum_bad(bodies, physical, setting):
    matrix, independent = costs(bodies, physical, setting)
    glyph_floors, rank_residuals = two_reductions(matrix)
    rank_floors, glyph_residuals = two_reductions(tuple(zip(*matrix)))
    row_first = verify_reductions(glyph_floors, rank_residuals, independent)
    col_first = verify_reductions(rank_floors, glyph_residuals, tuple(zip(*independent)))
    return {"glyph_first": row_first, "rank_first": col_first, "lower_bound": max(row_first, col_first),
            "glyph_floors": glyph_floors, "rank_residuals": rank_residuals,
            "rank_floors": rank_floors, "glyph_residuals": glyph_residuals}


def main():
    start_utc, start = trial.now(), perf_counter()
    controls = calibrate()
    panels = trial.load_panels()
    glyphs = tuple(panel[1] for panel in panels)
    order = sorted({glyph for body in glyphs for glyph in body})
    indices = {glyph: index for index, glyph in enumerate(order)}
    bodies = tuple(tuple(indices[glyph] for glyph in body) for body in glyphs)
    physical = tuple(
        tuple(order.index(int(digits, 5)) for _, _, digits in replay.read_physical(rows, layout)[1:])
        for _, _, rows, layout, _ in panels
    )
    rng = random.Random(SEED)
    findings = []
    for setting in trial.PRIMARY:
        events = proof.occurrences(bodies, setting, proof.site_stamps)
        independent_events = proof.occurrences(physical, setting, proof.physical_stamps)

        def build(scope):
            return proof.check_allowances(proof.merged_stamps(events, scope), proof.merged_stamps(independent_events, scope))

        low, high, layers = evaluate(len(bodies), build, rng, maximum=8)
        findings.append({"setting": setting.label, "lower_compatible_size": low, "upper_compatible_size": high,
                         "layers": layers, "full_packet_outside_count": minimum_bad(bodies, physical, setting)})
    note = trial.NOTE.read_text(encoding="utf-8")
    protocol = note.split("### Follow-up 6 — Find the largest compatible set of complete bodies without fitting a chart\n", 1)[1]
    protocol = protocol.split("\n### ", 1)[0].split("\n#### ", 1)[0]
    receipt = {"start_utc": start_utc, "end_utc": trial.now(), "seconds": round(perf_counter() - start, 6),
               "protocol_sha256": trial.digest(protocol.encode("utf-8")),
               "code": [trial.pin(trial.HERE / name) for name in
                        ("body_frontier.py", "chart_capacity.py", "alphabet_bound.py", "trial.py", "replay.py")],
               "inputs": [trial.pin(trial.SOURCE), trial.pin(trial.CSV), trial.pin(trial.RESULT / "chart_capacity.json")],
               "seed": SEED, "controls": controls, "findings": findings}
    trial.dump(trial.RESULT / "body_frontier.json", receipt)
    print(json.dumps({"seconds": receipt["seconds"], "controls": controls,
                      "size_intervals": [[entry["lower_compatible_size"], entry["upper_compatible_size"]] for entry in findings],
                      "lower_bounds": [entry["full_packet_outside_count"]["lower_bound"] for entry in findings]}))


if __name__ == "__main__":
    main()
