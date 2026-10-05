"""Synthetic proof-of-distinction for shared-permutation periodic injections."""
import itertools
import json
from pathlib import Path

OUT = Path(__file__).resolve().parent
ROOT = Path(__file__).resolve().parents[2]
K = 3
PERIOD = 4


def graph_from_phase_supports(supports):
    vertices = sorted(set().union(*supports))
    edges = {v: set() for v in vertices}
    for support in supports:
        for a, b in itertools.combinations(sorted(support), 2):
            edges[a].add(b)
            edges[b].add(a)
    return vertices, edges


def coloring(vertices, edges, k):
    """Return one deterministic k-coloring, or None, using exact backtracking."""
    order = sorted(vertices, key=lambda v: (-len(edges[v]), v))
    assigned = {}

    def visit(i):
        if i == len(order):
            return dict(assigned)
        v = order[i]
        forbidden = {assigned[n] for n in edges[v] if n in assigned}
        for color in range(k):
            if color not in forbidden:
                assigned[v] = color
                found = visit(i + 1)
                if found is not None:
                    return found
                del assigned[v]
        return None

    return visit(0)


def phase_maps(supports, base, permutation):
    maps = []
    for t, support in enumerate(supports):
        row = {}
        for label in sorted(support):
            value = base[label]
            for _ in range(t):
                value = permutation[value]
            row[label] = value
        if len(set(row.values())) != len(row):
            raise ValueError("phase map is not injective")
        maps.append(row)
    return maps


def all_valid_colorings(vertices, edges, k):
    count = 0
    first = None
    for vals in itertools.product(range(k), repeat=len(vertices)):
        candidate = dict(zip(vertices, vals))
        if all(candidate[a] != candidate[b] for a in vertices for b in edges[a]):
            count += 1
            if first is None:
                first = candidate
    return count, first


def evaluate(name, supports, permutation):
    if len(supports) != PERIOD or any(len(s) > K for s in supports):
        raise ValueError("fixture does not pass frozen old support condition")
    vertices, edges = graph_from_phase_supports(supports)
    count, base = all_valid_colorings(vertices, edges, K)
    result = {
        "name": name,
        "phase_supports": [sorted(s) for s in supports],
        "old_max_phase_support": max(map(len, supports)),
        "old_phase_support_pass": True,
        "vertices": vertices,
        "union_graph_edge_count": sum(map(len, edges.values())) // 2,
        "exact_shared_base_colorings": count,
        "shared_map_condition_pass": count > 0,
    }
    if base is not None:
        maps = phase_maps(supports, base, permutation)
        result.update({"example_base_map": base,
                       "common_permutation": permutation,
                       "derived_phase_maps": maps,
                       "all_phase_maps_injective": True})
    else:
        result["independent_phase_injections"] = [
            {label: color for color, label in enumerate(sorted(support))}
            for support in supports]
        result["independent_phase_injections_exist"] = all(
            len(mapping) == len(set(mapping.values())) for mapping in result["independent_phase_injections"])
    return result


def main():
    started = json.loads((OUT / "STARTED.json").read_text(encoding="utf-8-sig"))
    source = Path(__file__).resolve().relative_to(ROOT).as_posix()
    if started["sources"].get(source) != started["source_sha256"]:
        raise ValueError("frozen source SHA mismatch")
    if started["settings"] != {
            "period": PERIOD, "plaintext_alphabet_size": K,
            "phase_maps": "M_t = sigma^t composed with one shared base map f, all bodies reset at phase zero",
            "phase_injectivity": "f restricted to labels seen in each residue class is injective",
            "negative_supports": [[0, 1, 2], [0, 1, 3], [0, 2, 3], [1, 2, 3]],
            "positive_supports": [[0, 1, 2], [1, 2, 3], [0, 1, 2], [1, 2, 3]],
            "common_permutation": [1, 2, 0], "seed": None,
            "criterion": "Both controls pass max phase support <= 3; positive admits one shared 3-coloring and common-permutation phase maps, while negative has zero shared colorings despite independent per-phase injections.",
            "eye_input": False}:
        raise ValueError("frozen settings mismatch")

    positive = evaluate("shared-map positive", [{0, 1, 2}, {1, 2, 3}, {0, 1, 2}, {1, 2, 3}], [1, 2, 0])
    negative = evaluate("independent-phase-only negative", [{0, 1, 2}, {0, 1, 3}, {0, 2, 3}, {1, 2, 3}], [1, 2, 0])
    if not positive["shared_map_condition_pass"] or not positive["all_phase_maps_injective"]:
        raise ValueError("positive planted shared-map control failed")
    if negative["shared_map_condition_pass"] or not negative["independent_phase_injections_exist"]:
        raise ValueError("negative distinguishing control failed")
    result = {
        "schema": "periodic-shared-map-synthetic-design-v1",
        "status": "PASS",
        "rule": "For period T, a single partial base map f labels every ciphertext symbol; phase t uses sigma^t(f(c)) for one shared plaintext permutation sigma. Each phase map must be injective on labels observed at that phase.",
        "invariant": "Build a graph on labels with an edge for every pair co-occurring in any one phase support. A shared f exists exactly when this graph is K-colorable. The prior max-support check sees each phase clique separately; it can pass while their union graph is not K-colorable.",
        "controls": [positive, negative],
        "limits": "This is a necessary structural condition for the stated shared-map schedule, not a plaintext decoder. It does not test any Eye stream and does not exclude independently chosen phase maps, homophones, other schedules, or other reset rules.",
        "next_test_if_independently_justified": "Apply exact/complete K-colorability to phase-support graphs for a predeclared alphabet size and period menu; report UNKNOWN unless colorability is fully decided. A surviving coloring remains compatibility only and requires complete message-level key/text validation."
    }
    with (OUT / "result.json").open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(result, stream, ensure_ascii=False, indent=2)
        stream.write("\n")
    print(json.dumps({"status": "PASS", "positive_colorings": positive["exact_shared_base_colorings"],
                      "negative_colorings": negative["exact_shared_base_colorings"],
                      "old_phase_support_passes": 2}))


if __name__ == "__main__":
    main()
