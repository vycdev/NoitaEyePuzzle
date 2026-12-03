"""Certify adjacency-deletion tolerance via physical cuts and disjoint paths."""

from collections import Counter, deque
import gzip
import hashlib
from itertools import combinations, product
import json
import random
import time

from replay import clusters
from screen import ROOT, SEED, read_input, save, utc

CAP_SECONDS = 600
TAPE = ROOT / "generated/work_W068/edge_tolerance_trees.jsonl.gz"


class SearchCap(Exception):
    pass


class UnitNetwork:
    def __init__(self, n, edges):
        self.edges = edges
        self.incidence = [[] for _ in range(n)]
        for edge, (left, right) in enumerate(edges):
            self.incidence[left].append((right, edge, 1))
            self.incidence[right].append((left, edge, -1))

    def path(self, start, target, flow, residual):
        previous = [None] * len(self.incidence)
        previous[start] = (-1, -1, 0)
        queue = deque([start])
        while queue and previous[target] is None:
            index = queue.popleft()
            for other, edge, direction in self.incidence[index]:
                through = flow[edge] * direction
                traversable = through < 1 if residual else through == 1
                if previous[other] is None and traversable:
                    previous[other] = (index, edge, direction)
                    queue.append(other)
        return previous

    def solve(self, start, target, include_paths=False):
        flow = [0] * len(self.edges)
        amount = 0
        while True:
            previous = self.path(start, target, flow, residual=True)
            if previous[target] is None:
                cut = {index for index, edge in enumerate(previous) if edge is not None}
                break
            cursor = target
            while cursor != start:
                cursor, edge, direction = previous[cursor]
                flow[edge] += direction
            amount += 1
        paths = []
        if include_paths:
            for _ in range(amount):
                previous = self.path(start, target, flow, residual=False)
                cursor = target
                trail = []
                while cursor != start:
                    cursor, edge, _ = previous[cursor]
                    flow[edge] = 0
                    trail.append(edge)
                paths.append(trail[::-1])
        return amount, cut, paths


def certified_tree(n, edges, deadline=float("inf")):
    """Gusfield cut-tree construction, followed by path witnesses for its final edges."""
    network = UnitNetwork(n, edges)
    parent = [0] * n
    capacity = [0] * n
    for source in range(1, n):
        if time.perf_counter() >= deadline:
            raise SearchCap
        target = parent[source]
        weight, side, _ = network.solve(source, target)
        capacity[source] = weight
        for index in side:
            if index not in (0, source) and parent[index] == target:
                parent[index] = source
        if target != 0 and parent[target] in side:
            parent[source] = parent[target]
            parent[target] = source
            capacity[source], capacity[target] = capacity[target], weight
    proofs = []
    for node in range(1, n):
        if time.perf_counter() >= deadline:
            raise SearchCap
        capacity_check, _, paths = network.solve(node, parent[node], include_paths=True)
        assert capacity_check == capacity[node]
        proofs.append([node, parent[node], capacity[node], paths])
    return proofs


def tree_side(graph, begin, blocked):
    visited = {blocked, begin}
    pending = [begin]
    while pending:
        node = pending.pop()
        for other, _ in graph[node]:
            if other not in visited:
                visited.add(other)
                pending.append(other)
    return visited - {blocked}


def verify_tree(n, physical_edges, proofs):
    """Directly check each tree split and independent physical path pack."""
    graph = [[] for _ in range(n)]
    for source, target, weight, _ in proofs:
        assert 0 <= source < n and 0 <= target < n and source != target
        graph[source].append((target, weight))
        graph[target].append((source, weight))
    assert len(proofs) == n - 1 and len(tree_side(graph, 0, -1)) == n
    for source, target, weight, paths in proofs:
        assert weight == len(paths)
        source_side = tree_side(graph, source, target)
        cut_capacity = sum((left in source_side) != (right in source_side) for left, right in physical_edges)
        assert cut_capacity == weight, (source, target, cut_capacity, weight)
        used = set()
        for path in paths:
            cursor = source
            vertices = {cursor}
            for edge in path:
                assert 0 <= edge < len(physical_edges) and edge not in used
                used.add(edge)
                a, b = physical_edges[edge]
                assert cursor in (a, b)
                cursor = b if cursor == a else a
                assert cursor not in vertices
                vertices.add(cursor)
            assert cursor == target
    return graph


def literal_min_cuts(n, edges):
    pairs = list(combinations(range(n), 2))
    minima = {(a, b): len(edges) for a, b in pairs}
    for mask in range(1, 1 << (n - 1)):
        inside = [(mask >> vertex) & 1 for vertex in range(n)]
        weight = sum(inside[a] != inside[b] for a, b in edges)
        for a, b in pairs:
            if inside[a] != inside[b]:
                minima[a, b] = min(minima[a, b], weight)
    return minima


def threshold_membership(proofs, n, k):
    adjacency = [[] for _ in range(n)]
    for source, target, weight, _ in proofs:
        if weight >= k:
            adjacency[source].append(target)
            adjacency[target].append(source)
    return clusters(adjacency)


def tiny_controls():
    rng = random.Random(SEED + 2)
    four_pairs = tuple(combinations(range(4), 2))
    sets = [(4, [pair for pair, m in zip(four_pairs, vector) for _ in range(m)])
            for vector in product(range(3), repeat=len(four_pairs))]
    for _ in range(64):
        sets.append((8, [(h, t) for h, t in product(range(4), range(4, 8)) for _ in range(rng.randrange(3))]))
    checked = 0
    for n, edges in sets:
        proof = certified_tree(n, edges)
        verify_tree(n, edges, proof)
        exact = literal_min_cuts(n, edges)
        thresholds = [threshold_membership(proof, n, k) for k in range(1, max(exact.values()) + 2)]
        for (start, end), weight in exact.items():
            value = sum(membership[start] == membership[end] for membership in thresholds)
            assert value == weight
        checked += len(exact)
    return {"exhaustive_four_vertex_multigraphs": 729, "seeded_eight_vertex_graphs": 64,
            "literal_pair_cut_checks": checked, "seed": SEED + 2}


def double_edges(bodies, phase_mask, label_count):
    edges = []
    for index, body in enumerate(bodies):
        phase = (phase_mask >> index) & 1
        for cell, (a, b) in enumerate(zip(body, body[1:])):
            if (cell + phase) % 2:
                edges.append((label_count + a, b))
    return edges


def physical_double_edges(bodies, phase_mask, label_count):
    edges = []
    for index, body in enumerate(bodies):
        first_double = 0 if phase_mask & (1 << index) else 1
        edges.extend((label_count + body[t], body[t + 1]) for t in range(first_double, len(body) - 1, 2))
    return edges


def strongest_cohorts(proof, label_count):
    aims = (2, 31)
    best = {aim: {"k": 0, "cohort": []} for aim in aims}
    for k in range(1, max(row[2] for row in proof) + 1):
        classes = threshold_membership(proof, 2 * label_count, k)
        cohorts = {}
        for label in range(label_count):
            cohorts.setdefault((classes[label], classes[label + label_count]), []).append(label)
        largest = max(cohorts.values(), key=len)
        for aim in aims:
            if len(largest) >= aim:
                best[aim] = {"k": k, "cohort": largest}
    return best


def main():
    start = utc()
    wall = time.perf_counter()
    controls = tiny_controls()
    print(json.dumps(controls, sort_keys=True), flush=True)
    bodies, physical = read_input()
    search_start = time.perf_counter()
    generated_masks = 0
    with TAPE.open("xb") as raw:
        with gzip.GzipFile(filename="", fileobj=raw, mode="wb", mtime=0) as compressed:
            for mask in range(256):
                try:
                    proof = certified_tree(166, double_edges(bodies, mask, 83), search_start + CAP_SECONDS)
                except SearchCap:
                    break
                compressed.write((json.dumps([mask, proof], separators=(",", ":")) + "\n").encode("utf-8"))
                generated_masks += 1
    search_seconds = time.perf_counter() - search_start
    print(json.dumps({"masks_certified_by_producer": generated_masks, "search_seconds": search_seconds}), flush=True)
    histograms = {2: Counter(), 31: Counter()}
    rows = []
    path_count = 0
    edge_count = 0
    with gzip.open(TAPE, "rt", encoding="utf-8") as handle:
        for mask_expected, line in enumerate(handle):
            mask, proof = json.loads(line)
            assert mask == mask_expected
            verify_tree(166, physical_double_edges(physical, mask, 83), proof)
            strongest = strongest_cohorts(proof, 83)
            for aim in histograms:
                histograms[aim][strongest[aim]["k"]] += 1
            rows.append({"phase_mask": mask, "cohorts": strongest})
            path_count += sum(weight for _, _, weight, _ in proof)
            edge_count += sum(len(path) for _, _, _, paths in proof for path in paths)
    assert len(rows) == generated_masks
    result = {"start_utc": start, "end_utc": utc(), "wall_seconds": time.perf_counter() - wall,
              "search_seconds": search_seconds, "search_cap_seconds": CAP_SECONDS,
              "controls": controls, "verified_phase_masks": generated_masks,
              "unresolved_phase_masks": 256 - generated_masks, "path_count": path_count,
              "path_edges_replayed": edge_count, "min_connectivity_histograms_by_cohort_threshold": histograms,
              "certificate": {"file": str(TAPE.relative_to(ROOT)), "bytes": TAPE.stat().st_size,
                              "sha256": hashlib.sha256(TAPE.read_bytes()).hexdigest()}, "phase_results": rows}
    save("edge_tolerance.json", result)
    print(json.dumps({k: v for k, v in result.items() if k != "phase_results"}, sort_keys=True))


if __name__ == "__main__":
    main()
