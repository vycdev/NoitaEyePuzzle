"""Replay cross-panel proofs and independently maximize retained pair comparisons."""

import argparse
import json
import resource
from collections import Counter, defaultdict
from itertools import combinations, product
from time import process_time

from verify import OUT, check_lazy, comparisons, read_csv, rows_of, vertex_pair
from verify_obstructions import cyclic, replay_walk, same_pair, sha, shortest_under

WIDTH_CAP = 18


def cross_panel_proof(panels, summary):
    native = rows_of(panels)
    identities = [i for i, panel in enumerate(panels) for _ in panel]
    eligible = {i for i, word in enumerate(native) if not cyclic(word)}
    assert sorted(eligible) == summary["individually_feasible"]
    edges = comparisons(native)
    groups = defaultdict(list)
    for edge in edges:
        if edge[0] in eligible:
            groups[frozenset(edge[2:])].append(edge)
    equations = [same_pair(a, b) for group in groups.values() for a, b in combinations(group, 2)
                 if identities[a[0]] != identities[b[0]]]
    chain = summary["chain"]
    if chain is None:
        shortest_under(equations, 2 * len(native) + 1, len(native))
        return None
    parity_sum = 0
    variable_occurrences = Counter()
    for a, b in chain:
        assert 0 <= a < b < len(edges)
        i, j, parity = same_pair(edges[a], edges[b])
        assert i in eligible and j in eligible and identities[i] != identities[j]
        variable_occurrences.update((i, j))
        parity_sum ^= parity
    assert parity_sum and all(count % 2 == 0 for count in variable_occurrences.values())
    shortest_under(equations, len(chain), len(native))
    return len(chain)


def verify_cross_panel(panels):
    summary = json.loads((OUT / "cross_panel.json").read_text())
    length = cross_panel_proof(panels, summary)
    anchor, count = replay_walk(panels, "W381|cross-panel-anchor")
    assert count == summary["anchor_moves"] and sha(anchor) == summary["anchor_sha256"]
    assert [row["number"] for row in summary["draws"]] == list(range(199))
    counts = Counter()
    for draw in summary["draws"]:
        proposal, moves = replay_walk(anchor, f"W381|cross-panel-null|{draw['number']}")
        assert moves == draw["moves"] and sha(proposal) == draw["sha256"]
        native = rows_of(proposal)
        excluded_rows = [i for i, word in enumerate(native) if cyclic(word)]
        assert excluded_rows == draw["bad_rows"]
        if excluded_rows:
            assert draw["joint"] is None
            counts["locally_excluded"] += 1
            continue
        assert draw["joint"] is not None
        labels = sorted(set(sum(native, ())))
        coverage = check_lazy(draw["joint"], native, labels)
        counts["joint_excluded" if coverage else "joint_feasible"] += 1
    return {"cross_panel_chain_length": length, **counts}


def pair_observations(segments):
    pairs = defaultdict(list)
    for edge in comparisons(segments):
        pairs[frozenset(edge[2:])].append(edge)
    return pairs.values()


def literal_cost(segments, mask):
    return sum(len(group) - max(Counter(vertex_pair(edge, mask) for edge in group).values())
               for group in pair_observations(segments))


def maximize_kept(segments):
    tables = []
    accumulated = 0
    for group in pair_observations(segments):
        if len(group) == 1:
            accumulated += 1
            continue
        keys = tuple(sorted({edge[0] for edge in group}, reverse=True))
        if len(keys) > WIDTH_CAP:
            return None, len(keys)
        table = {}
        for values in product((False, True), repeat=len(keys)):
            mask = sum((1 << key) for key, value in zip(keys, values) if value)
            table[values] = max(Counter(vertex_pair(edge, mask) for edge in group).values())
        tables.append((keys, table))

    peak = 0
    while tables:
        involved = defaultdict(set)
        for scope, _ in tables:
            for variable in scope:
                involved[variable].update(scope)
        variable = min(involved, key=lambda x: (len(involved[x]), -x))
        boundary = sorted(involved[variable] - {variable}, reverse=True)
        peak = max(peak, len(boundary) + 1)
        if peak > WIDTH_CAP:
            return None, peak
        selected = [(scope, old) for scope, old in tables if variable in scope]
        tables = [(scope, old) for scope, old in tables if variable not in scope]
        combined = {}
        for values in product((False, True), repeat=len(boundary)):
            row = dict(zip(boundary, values))
            scores = []
            for phase in (False, True):
                row[variable] = phase
                scores.append(sum(table[tuple(row[index] for index in scope)] for scope, table in selected))
            combined[values] = max(scores)
        if boundary:
            tables.append((tuple(boundary), combined))
        else:
            accumulated += combined[()]
    return accumulated, peak


def verify_optimum(panels):
    from row_robustness import tiny_segments

    archived = json.loads((OUT / "row_optimum.json").read_text())
    assert len(archived["controls"]) == 256
    for i, reported in enumerate(archived["controls"]):
        tiny = tiny_segments(i)
        kept, _ = maximize_kept(tiny)
        total = sum(len(word) - 1 for word in tiny)
        brute = min(literal_cost(tiny, mask) for mask in range(1 << len(tiny)))
        assert reported["minimum"] == total - kept == brute == literal_cost(tiny, reported["mask"])

    native = rows_of(panels)
    kept, peak = maximize_kept(native)
    real = archived["eye"]
    answer = {"control_optima_replayed": 256, "independent_width": peak}
    if kept is None or real.get("status") == "UNKNOWN":
        return {**answer, "status": "UNKNOWN"}
    assert 0 <= real["mask"] < 1 << len(native)
    edge_count = sum(len(word) - 1 for word in native)
    assert edge_count - kept == real["minimum"] == literal_cost(native, real["mask"])
    return {**answer, "minimum": real["minimum"]}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu-cap", type=int, required=True)
    args = parser.parse_args()
    resource.setrlimit(resource.RLIMIT_CPU, (args.cpu_cap, args.cpu_cap))
    started = process_time()
    panels = read_csv()
    cross = verify_cross_panel(panels)
    optimum = verify_optimum(panels)
    record = {"cross_panel": cross, "optimum": optimum, "cpu_seconds": process_time() - started}
    (OUT / "verify_row.json").write_text(json.dumps(record, separators=(",", ":")) + "\n")
    print(record)


if __name__ == "__main__":
    main()
