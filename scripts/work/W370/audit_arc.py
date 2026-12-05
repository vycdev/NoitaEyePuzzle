"""Verify the stored integer arc certificates from a second graph construction."""

import gzip
import json
from collections import Counter

import arc
import run
from corpus import NAMES, triangles


def graph_from_rows():
    panels = json.loads((run.DERIVED / "messages.json").read_text(encoding="utf-8"))["messages"]
    counts = Counter()
    vertices = set()
    total = 0
    for name in NAMES:
        frame = [triangle["value"] for triangle in triangles(panels[name]["rows"])]
        assert frame[1] == 66
        vertices.update(frame[1:])
        for lane in range(5):
            wire = frame[lane + 2::5]
            counts.update(zip(wire, wire[1:]))
            total += len(wire) - 1
    assert total == sum(counts.values())
    return tuple(sorted(vertices)), counts


def verify_weights(vertices, graph, weights):
    results = []
    for incoming in (False, True):
        bound = 0
        for a in vertices:
            frequencies = Counter(
                graph[(b, a) if incoming else (a, b)] for b in vertices
            )
            frequencies.pop(0, None)
            assert sum(frequencies.values()) <= 30
            offset = 0
            for count in reversed(range(1, max(frequencies, default=0) + 1)):
                next_offset = offset + frequencies[count]
                bound += count * sum(weights[offset:next_offset])
                offset = next_offset
        results.append(bound)
    return tuple(results)


def complex_blocks(vertices, graph, phase):
    cos_scaled, sin_scaled = phase
    same = []
    opposite = []
    for a in vertices:
        same.append([cos_scaled * (graph[a, b] + graph[b, a]) for b in vertices])
        opposite.append([sin_scaled * (graph[a, b] - graph[b, a]) for b in vertices])
    return same, opposite


def centered_block(block):
    n = len(block)
    columns = tuple(map(sum, zip(*block)))
    whole_sum = sum(columns)
    centered = []
    for row in block:
        row_sum = sum(row)
        centered.append([(n*value - row_sum - col_sum)*n + whole_sum
                         for value, col_sum in zip(row, columns)])
    assert all(sum(row) == 0 for row in centered)
    assert all(sum(column) == 0 for column in zip(*centered))
    return centered


def check_factor(vertices, graph, phase, upper, factor):
    n = len(vertices)
    scale = 2 * n*n * 10**6
    same, opposite = map(centered_block, complex_blocks(vertices, graph, phase))
    assert all(len(row) == i+1 for i, row in enumerate(factor)) and len(factor) == 2*n
    margins = []
    for i, left in enumerate(factor):
        part, x = divmod(i, n)
        diagonal = upper*scale - 1000*same[x][x] - sum(entry**2 for entry in left)
        absolute_off = 0
        for j, right in enumerate(factor):
            if j == i:
                continue
            other, y = divmod(j, n)
            if part == other:
                original = same[x][y]
            elif part:
                original = -opposite[x][y]
            else:
                original = opposite[x][y]
            gram = sum(a*b for a, b in zip(left, right))
            absolute_off += abs(-1000*original - gram)
        margins.append(diagonal - absolute_off)
    return min(margins)


def main():
    receipt = json.loads(arc.RECEIPT_PATH.read_text(encoding="utf-8"))
    assert receipt["exact_factor_pin"] == run.fingerprint(arc.FACTOR_PATH)
    with gzip.open(arc.FACTOR_PATH, "rt", encoding="ascii") as source:
        factors = json.load(source)
    start = run.now()
    vertices, graph = graph_from_rows()
    assert len(vertices) == 83 and sum(graph.values()) == receipt["edge_counts"]
    phases, weights = arc.trig_tables()
    assert tuple(receipt["certified_arc_weights"]) == weights
    assert all(tuple(x) == y for x, y in zip(receipt["phases"], phases))
    assert len(phases) == len(receipt["phases"]) == len(factors) == len(receipt["bounds"]) == 83
    rows, columns = verify_weights(vertices, graph, weights)
    assert rows == receipt["row_score_lower"] and columns == receipt["column_score_lower"]
    checks = []
    bad_factor_margin = None
    for phase, result, factor in zip(phases, receipt["bounds"], factors):
        if factor is None:
            assert result["upper_milli"] is None
            continue
        upper = result["upper_milli"]
        margin = check_factor(vertices, graph, phase, upper, factor)
        assert margin > 0 and margin == result["exact_minimum_margin"], result
        gap_numerator = 1000 * max(rows, columns) - len(vertices)*upper*10**6
        units_per_exception = 1000 * (2 * 10**6 + 4)
        exceptions = max(0, -(-gap_numerator // units_per_exception))
        assert exceptions == result["exception_lower_bound"]
        checks.append((result["increment"], margin, exceptions))
        if bad_factor_margin is None:
            factor[0][0] += 10**9
            bad_factor_margin = check_factor(vertices, graph, phase, upper, factor)
            assert bad_factor_margin < 0
    run.dump(run.RESULTS / "arc_audit.json", {
        "start_utc": start, "end_utc": run.now(), "independent_edge_mass": sum(graph.values()),
        "distinct_edges": len(graph), "bad_factor_margin": bad_factor_margin,
        "checks_increment_margin_exceptions": checks,
    })
    print({"verified": len(checks), "perturbed_factor_rejected": bad_factor_margin is not None})


if __name__ == "__main__":
    main()
