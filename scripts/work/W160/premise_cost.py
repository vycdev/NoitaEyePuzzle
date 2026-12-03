"""Price the internal singleton-column assumptions for return certificates."""

import argparse
import json
from collections import defaultdict, deque
from itertools import combinations, product

from audit import RECIPES, checked_catalogue, graph_label, load_rows
from catalogues import name
from followup import LOCAL_WITNESS
from one_cell import witness_links
from recurrence import scan
from relations import Incidence, LITERAL_SECTION, checked_graph, ordered_pair

CAP = 100_000


def routes(vertices, edges, targets):
    links = {v: set() for v in vertices}
    for a, b in edges:
        links[a].add(b)
        links[b].add(a)
    out = {}
    for start, end in targets:
        predecessor = {start: None}
        queue = deque([start])
        while queue and end not in predecessor:
            pivot = queue.popleft()
            for peer in sorted(links[pivot] - predecessor.keys()):
                predecessor[peer] = pivot
                queue.append(peer)
        if end not in predecessor:
            return None
        chain = []
        while end is not None:
            chain.append(end)
            end = predecessor[end]
        out[start, chain[0]] = chain[::-1]
    return out


def subsets(vertices, anchor_edges, candidates, targets):
    seen = 0
    candidate_edges = {
        key: set(combinations(sorted(column), 2)) for key, column in candidates.items()
    }
    for size in range(len(candidates) + 1):
        for chosen in combinations(sorted(candidates), size):
            seen += 1
            if seen > CAP:
                return None, None, "capped", CAP
            edges = anchor_edges.union(*(candidate_edges[key] for key in chosen))
            paths = routes(vertices, edges, targets)
            if paths is not None:
                return chosen, paths, "exact", seen
    return None, None, "impossible", seen


def partition_search(vertices, initial, columns, targets):
    spot = {cell: i for i, cell in enumerate(vertices)}
    states = deque([(initial, 0)])
    seen = {initial}
    needs = [(spot[a], spot[b]) for a, b in targets]
    moves = [tuple(map(spot.__getitem__, column)) for column in columns]
    while states:
        groups, distance = states.popleft()
        if all(groups[a] == groups[b] for a, b in needs):
            return distance, "exact", len(seen)
        for move in moves:
            labels = {groups[i] for i in move}
            if len(labels) <= 1:
                continue
            root = min(labels)
            nxt = tuple(root if x in labels else x for x in groups)
            if nxt not in seen:
                if len(seen) == CAP:
                    return None, "capped", len(seen)
                seen.add(nxt)
                states.append((nxt, distance + 1))
    return None, "impossible", len(seen)


def controls():
    a, b, c = (0, 0), (0, 1), (0, 2)
    vertices = (a, b, c)
    cases = (
        ("one_column_three_peers", set(), {0: {a, b, c}}, ((a, b), (a, c)), 1),
        ("two_column_relay", set(), {0: {a, b}, 1: {b, c}}, ((a, c),), 2),
        ("anchor_supplies_one_leg", {(a, b)}, {0: {a, b}, 1: {b, c}}, ((a, c),), 1),
        ("one_leg_absent", set(), {0: {a, b}}, ((a, c),), None),
    )
    out = {}
    for label, edges, columns, targets, expected in cases:
        chosen, _, status, _ = subsets(vertices, edges, columns, targets)
        initial = (a, a if (a, b) in edges else b, c)
        observed, independent, _ = partition_search(vertices, initial, columns.values(), targets)
        assert observed == expected and status == independent
        assert (len(chosen) if chosen is not None else None) == observed
        out[label] = observed
    return out


def dot_column(origin):
    pattern, col = origin[:2]
    return pattern not in ("", LITERAL_SECTION) and pattern[col] == "."


def checked_component(rows, vertices, targets, full, anchor):
    graph, replay = full
    anchor_graph, anchor_replay = anchor
    members = set(vertices)
    graph_columns = defaultdict(set)
    anchor_edges = set()
    for edge, origins in graph.edges.items():
        a, b = edge
        if a not in members:
            continue
        if edge in anchor_graph.edges:
            anchor_edges.add(edge)
        for origin in origins:
            if dot_column(origin):
                graph_columns[origin].update((a, b))
    replay_columns = {
        ident: cells for ident, cells in replay.columns.items()
        if len(cells) >= 2 and next(iter(cells)) in members
    }
    optional = {ident: column for ident, column in replay_columns.items() if dot_column(ident)}
    assert dict(graph_columns) == optional

    chosen, paths, status, subsets_seen = subsets(vertices, anchor_edges, graph_columns, targets)
    initial = tuple(anchor_replay.labels[cell] for cell in vertices)
    minimum, independent_status, partitions_seen = partition_search(
        vertices, initial, optional.values(), targets
    )
    assert status != "impossible" and independent_status != "impossible"
    if "capped" in (status, independent_status):
        return {"status": "UNKNOWN", "subsets_checked": subsets_seen, "partitions_checked": partitions_seen}
    assert len(chosen) == minimum

    selected = set(chosen)
    columns = {key: cells for key, cells in replay_columns.items() if key in selected or not dot_column(key)}
    memberships = defaultdict(set)
    for key, cells in columns.items():
        for cell in cells:
            memberships[cell].add(key)
    reference = Incidence(memberships, columns, replay.labels)
    path_records = []
    for (a, b), chain in paths.items():
        assert reference.distance(a, b) == len(chain) - 1
        path_records.append({
            "path": list(map(name, chain)),
            "cards": [rows[p][i] for p, i in chain],
            "anchor_endpoint_labels": [name(anchor_replay.labels[a]), name(anchor_replay.labels[b])],
            "full_component": name(replay.labels[a]),
            "step_origins": [sorted(reference.origins(left, right)) for left, right in zip(chain, chain[1:])],
        })
        assert all(path_records[-1]["step_origins"])
    return {
        "status": "exact",
        "cost": minimum,
        "used_columns": [[pat, col, list(map(name, sorted(optional[pat, col])))] for pat, col in chosen],
        "subsets_checked": subsets_seen, "partitions_checked": partitions_seen,
        "operation_paths": path_records,
    }


def assess(rows, patterns, prefix=False, literal=False):
    full = checked_graph(rows, patterns, "all", prefix=prefix, literal=literal)
    anchor = checked_graph(rows, patterns, "anchor", prefix=prefix, literal=literal)
    _, certificates, _ = scan(rows, full)
    full_graph, full_replay = full
    by_demands = {}
    reports = []
    for witness in sorted(certificates):
        grouped = defaultdict(list)
        for a, b in witness_links(witness):
            if anchor[1].labels[a] != anchor[1].labels[b]:
                grouped[full_replay.labels[a]].append(ordered_pair(a, b))
        parts = []
        for label, targets in sorted(grouped.items()):
            key = (label, tuple(targets))
            if key not in by_demands:
                by_demands[key] = checked_component(rows, full_graph.components[label], targets, full, anchor)
            parts.append(by_demands[key])
        exact = all(p["status"] == "exact" for p in parts)
        earlier, later = witness
        reports.append({
            "earlier": list(map(name, earlier)), "later": list(map(name, later)),
            "is_original_e4_w4": witness == LOCAL_WITNESS,
            "minimum": sum(p["cost"] for p in parts) if exact else None,
            "component_proofs_without_anchor_links": parts,
        })
    costs = [r["minimum"] for r in reports if r["minimum"] is not None]
    return {"minimum": min(costs) if len(costs) == len(reports) and costs else None, "conflicts": reports}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--controls-only", action="store_true")
    args = parser.parse_args()
    outcomes = {"controls": controls()}
    if not args.controls_only:
        rows = load_rows()
        patterns = {key: checked_catalogue(rows, recipe)[0] for key, recipe in RECIPES.items()}
        cases = {
            graph_label(key, "all", False, prefix): assess(rows, patterns[key], prefix)
            for key, prefix in product(RECIPES, (False, True))
        }
        cases["constructive_100_2.all.intact.literal_sections"] = assess(
            rows, patterns["constructive_100_2"], literal=True
        )
        outcomes["eye"] = cases
    print(json.dumps(outcomes, separators=(",", ":"), ensure_ascii=True))


if __name__ == "__main__":
    main()
