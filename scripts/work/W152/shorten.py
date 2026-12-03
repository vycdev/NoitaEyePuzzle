"""Extract and recheck the concrete dependencies of one-anchor conflicts."""

import argparse
from collections import defaultdict, deque

from congruence import infer, initial_edges, replay_proof
from study import Native, PAIRS, RESULTS, read_eye, read_json, save


def equivalence_path(graph, start, end):
    pending = deque([start])
    previous = {start: (None, None)}
    while pending and end not in previous:
        here = pending.popleft()
        for other, reason in graph[here]:
            if other not in previous:
                previous[other] = here, reason
                pending.append(other)
    assert end in previous, (start, end)
    steps = set()
    while end != start:
        end, reason = previous[end]
        steps.add(reason)
    return steps


def dependencies(physical, proof):
    edges = initial_edges(physical)
    origins = {i: None for i in range(len(edges))}
    effects = {}
    requirements = {}
    graph = defaultdict(list)

    def equate(x, y, step):
        graph[x].append((y, step))
        graph[y].append((x, step))

    for step, (kind, first, second) in enumerate(proof["transcript"]):
        if kind == "anchor":
            equate(tuple(first), tuple(second), step)
            requirements[step] = set()
            continue
        a, b = edges[first], edges[second]
        parents = {origins[i] for i in (first, second)} - {None}
        if kind in ("compose", "cancel_left", "cancel_right"):
            (left, right), derived = infer(kind, a, b)
            requirements[step] = parents | equivalence_path(graph, left, right)
            effects[step] = len(edges)
            origins[len(edges)] = step
            edges.append(derived)
        else:
            assert kind in ("function", "inverse")
            same = 1 if kind == "function" else 2
            forced = 3 - same
            requirements[step] = parents | equivalence_path(graph, a[same], b[same])
            equate(a[forced], b[forced], step)
    conflict = tuple(tuple(node) for node in proof["conflict"])
    frontier = list(equivalence_path(graph, *conflict))
    needed = set(frontier)
    while frontier:
        step = frontier.pop()
        for parent in requirements[step] - needed:
            needed.add(parent)
            frontier.append(parent)

    size = len(initial_edges(physical))
    renumber = {i: i for i in range(size)}
    observed = set()
    compact = []
    for step in sorted(needed):
        kind, first, second = proof["transcript"][step]
        if kind == "anchor":
            compact.append((kind, tuple(first), tuple(second)))
            continue
        compact.append((kind, renumber[first], renumber[second]))
        observed.update(i for i in (first, second) if i < size)
        if step in effects:
            renumber[effects[step]] = len(renumber)
    return {"conflict": conflict, "transcript": compact}, observed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--prior-cpu", type=float, default=0)
    args = parser.parse_args()
    native = Native(args.prior_cpu)
    _, rows, physical, audit = read_eye()
    initial = initial_edges(rows)
    assert initial == initial_edges(physical)
    passages = {r[0]: r[1:] for r in audit["registered_passages"]}
    original = read_json(RESULTS / "congruence.json")["eye"]
    results = {}
    for entry in original:
        anchors = tuple(entry["anchors"])
        if len(anchors) != 1 or entry["proof"] is None:
            continue
        proof, observed = dependencies(physical, entry["proof"])
        replay_steps = replay_proof(physical, anchors, proof)
        positions = []
        for i in sorted(observed):
            action, source, target = initial[i]
            chart, x, y = source[0], source[1], target[1]
            assert target[0] == chart and action in PAIRS[chart]
            offset = physical[action].index((x, y))
            left, start, _, right, dest, _ = passages[action]
            positions.append({"edge_index": i, "chart": PAIRS[chart], "map": action,
                              "source": [left, start + offset, x], "target": [right, dest + offset, y]})
        results[str(anchors[0])] = {"steps": replay_steps, "original_steps": entry["steps_replayed"],
                                    "unique_registered_arrows": len({(p["map"], *p["source"], *p["target"])
                                                                     for p in positions}),
                                    "observed_edges": positions, "proof": proof}
    save("short_proofs", {"one_anchor": results, **native.checkpoint()})
    print({name: (x["steps"], x["unique_registered_arrows"]) for name, x in results.items()}, flush=True)


if __name__ == "__main__":
    main()
