"""Exact row repair frontiers with a separate common alphabet inside each panel."""

from collections import Counter
import json
import random
import resource
from time import monotonic, process_time

from abelian import differences, direct_lattice, graph_lattice, signed_witness
from algebra import cancel_witness, set_bits, xor_columns, xor_rows
from frontier import bits_used, closure, max_inclusion, xor_graph
from inputs import GLYPHS, RESULTS, eyes, retained_ids, save
from scopes import lift


def scoped_pairs(groups, nodes):
    for group_index, group in enumerate(groups):
        for i, a in enumerate(group):
            for j in range(i + 1, len(group)):
                b = group[j]
                if nodes[a][0] == nodes[b][0]:
                    assert nodes[a][2] != nodes[b][2]
                    yield group_index, i, j, a, b


def classify(arrows, nodes, row_count, ids, law):
    if law == "xor":
        rank, groups = xor_graph(arrows, len(nodes), ids)
    else:
        rank, groups, _ = graph_lattice(arrows, len(nodes), row_count, ids)
    return rank, groups


def literal_proof(primary, physical, nodes, rows, ids, law, expected):
    rank, classes = expected
    candidates = []
    if law == "xor":
        r, groups, supports = xor_rows(primary, len(nodes), ids)
        assert (r, groups) == (rank, classes) == xor_columns(physical, len(nodes), rows, ids[::-1])
        for g, i, j, a, b in scoped_pairs(groups, nodes):
            trace = (supports[g][i - 1] if i else 0) ^ supports[g][j - 1]
            candidates.append((bits_used(trace), a, b, list(set_bits(trace))))
    else:
        r, groups, expressions = graph_lattice(primary, len(nodes), rows, ids)
        assert (r, groups) == (rank, classes) == direct_lattice(physical, len(nodes), rows, ids[::-1])
        for _, _, _, a, b in scoped_pairs(groups, nodes):
            proof = differences(expressions, a, b)
            candidates.append((len(proof), a, b, sorted(proof.items())))
    if not candidates:
        return None

    _, a, b, proof = min(candidates)
    if law == "xor":
        cancel_witness(physical, set(ids), proof, (a, b))
    else:
        signed_witness(physical, set(ids), dict(proof), a, b)
    return {"panel": nodes[a][0], "glyphs": [nodes[a][2], nodes[b][2]], "support": proof}


def sweep(primary, physical, nodes, row_count, available, law, oracle=None):
    rows = [[i for i in available if primary[i].row == row] for row in range(row_count)]
    cache = {}

    def incidences(mask):
        return [i for row in set_bits(mask) for i in rows[row]]

    def evaluation(mask):
        if mask not in cache:
            rank, groups = classify(physical, nodes, row_count, incidences(mask), law)
            cache[mask] = ((rank, groups), next(scoped_pairs(groups, nodes), None) is not None)
        return cache[mask]

    frontier = [(1 << row_count) - 1]
    obstructions = {}
    while True:
        bad = next((mask for mask in frontier if evaluation(mask)[1]), None)
        if bad is None:
            break
        for row in set_bits(bad):
            trial = bad ^ (1 << row)
            if evaluation(trial)[1]:
                bad = trial
        assert bad and bad not in obstructions
        proof = literal_proof(primary, physical, nodes, row_count, incidences(bad), law, evaluation(bad)[0])
        assert proof is not None
        support = proof["support"] if law == "xor" else [i for i, _ in proof["support"]]
        assert {physical[i].row for i in support} == set(set_bits(bad))
        obstructions[bad] = proof
        frontier = max_inclusion(
            choice for mask in frontier
            for choice in ([mask] if mask & bad != bad else [mask ^ (1 << row) for row in set_bits(bad)])
        )

    for mask in frontier:
        assert literal_proof(primary, physical, nodes, row_count, incidences(mask), law,
                             evaluation(mask)[0]) is None
    good = closure(frontier, row_count, upward=False)
    bad = closure(obstructions, row_count, upward=True)
    assert all(x + y == 1 for x, y in zip(good, bad)), law
    if oracle is not None:
        assert all(bool(entry) == oracle(mask) for mask, entry in enumerate(bad))

    counts = {n: [0, 0] for n in range(row_count + 1)}
    for mask, survived in enumerate(good):
        counts[bits_used(mask)][survived] += 1
    return {
        "menu": len(good), "evaluations": len(cache), "largest_survivor": max(map(bits_used, frontier)),
        "maximal_survivors": sorted(list(set_bits(mask)) for mask in frontier),
        "minimal_obstructions": [{"rows": list(set_bits(mask)), **proof}
                                 for mask, proof in sorted(obstructions.items())],
        "excluded_and_survived_by_retained_size": counts,
    }, bad


def qualify():
    rng = random.Random(2026120429607)
    counts = Counter()
    for _ in range(24):
        a0, a1, a2 = rng.sample(range(GLYPHS), 3)
        b0, b1 = rng.sample(range(GLYPHS), 2)
        c0, c1, c2 = rng.sample(range(GLYPHS), 3)
        for corrupt in (False, True):
            triangles = [
                (0, 0, [("A", 0, a0), ("B", 0, b0)]),
                (0, 1, [("A", 1, a1), ("B", 1, b1)]),
                (1, 0, [("B", 0, b0), ("C", 0, c0)]),
                (1, 1, [("B", 1, b1), ("C", 1, c1)]),
                (2, 0, [("A", 1, a1), ("C", 0, c0)]),
                (2, 1, [("A", 2, a2 if corrupt else a0), ("C", 1, c1)]),
            ]
            duplicates = [
                (0, 0, [("A", 0, a0), ("C", 0, c0)]),
                (0, 1, [("A", 1, a1), ("C", 1, c1)]),
                (1, 0, [("A", 2, a0), ("C", 2, c0)]),
                (1, 1, [("A", 3, a1), ("C", 3, c2 if corrupt else c1)]),
            ]
            for name, records, row_count in (("shifted_triangle", triangles, 3), ("anchor", duplicates, 2)):
                arrows, nodes = lift(records, "panel")
                for law in ("xor", "abelian"):
                    expected = corrupt and (law == "xor" or name == "anchor")
                    result, _ = sweep(arrows, arrows, nodes, row_count, range(len(arrows)), law,
                                      oracle=lambda m: expected and m == (1 << row_count) - 1)
                    counts["menus_checked"] += result["menu"]
                    counts[name + "_full_expected_exclusions"] += expected
                    counts[name + "_law_configurations"] += 1
    return dict(counts)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (600, 601))
    wall, cpu = monotonic(), process_time()
    q = qualify()
    previous = json.loads((RESULTS / "scopes.json").read_text())["eye"]["panel"]["cases"]
    assert all(case["within_panel_distinct_label_pairs"] for case in previous)

    passages, primary, _, cat = eyes()
    layouts = [
        (r, j, [(p.left, p.left_start + j, a.source), (p.right, p.right_start + j, a.target)])
        for a in primary for r, j in [(a.row, a.offset)] for p in [passages[r]]
    ]
    grid = [(int(item["row"][1:]) - 1, item["offset"],
             [(c["panel"], c["body"], c["label"]) for c in item["cells"]])
            for item in cat["incidences_by_id"]]
    lifted, nodes = lift(layouts, "panel")
    physical, other_nodes = lift(grid, "panel")
    assert lifted == physical and nodes == other_nodes

    results = {}
    for trim in (0, 4):
        ids = retained_ids(primary, passages, trim, -1)
        xor_result, xor_bad = sweep(lifted, physical, nodes, len(passages), ids, "xor")
        abelian_result, abelian_bad = sweep(lifted, physical, nodes, len(passages), ids, "abelian")
        assert all(x >= z for x, z in zip(xor_bad, abelian_bad))
        results[trim] = {"xor": xor_result, "abelian": abelian_result,
                         "only_xor_excluded": sum(x - z for x, z in zip(xor_bad, abelian_bad))}
    result = {"seed": 2026120429607, "qualification": q, "eyes": results,
              "time": {"seconds": monotonic() - wall, "cpu_seconds": process_time() - cpu}}
    save("scoped_frontier.json", result)
    print(q, result["time"])


if __name__ == "__main__":
    main()
