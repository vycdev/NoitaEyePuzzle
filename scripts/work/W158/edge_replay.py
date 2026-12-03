"""Independent prefix, adjacency and reverse-score checks for the W158 edge null."""

import json
import resource
from collections import Counter
from hashlib import sha256
from random import Random
from time import process_time

from scripts.work.W158.replay import (
    RESULTS, ReverseScoreMenu, independent_eyes, json_read, require,
)


def rebuild_null(original, rng):
    # Reconstruct each draw from ordered edge indices rather than consuming
    # mutable edge stacks while walking the graph.
    arcs = {}
    for position in range(24, len(original) - 1):
        a, b = original[position:position + 2]
        arcs.setdefault(a, []).append((position, b))
    edges = len(original) - 25
    for attempt in range(1, 10001):
        locations = {}
        for label, outgoing in arcs.items():
            priorities = list(range(len(outgoing)))
            rng.shuffle(priorities)
            locations[label] = tuple(outgoing[i] for i in reversed(priorities))
        consumed = Counter()
        used_edges = set()
        path = list(original[:25])
        next_arcs = locations.get(path[-1], ())
        while consumed[path[-1]] < len(next_arcs):
            step = path[-1]
            edge, destination = next_arcs[consumed[step]]
            require(edge not in used_edges, "Replayed the same directed edge occurrence twice")
            used_edges.add(edge)
            consumed[step] += 1
            path.append(destination)
            next_arcs = locations.get(path[-1], ())
        if len(used_edges) == edges:
            return tuple(path), attempt
    raise TimeoutError("Independent edge-shuffle rejection cap")


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    bodies = independent_eyes()
    records = json_read("edge_null.json")
    require(len(records["nulls"]) == 199 and records["prefix_length"] == 25,
            "Incorrect edge-null menu")
    menu = ReverseScoreMenu()
    original_scores = menu.scores(bodies)
    minima = list(map(min, original_scores))
    matches = [0, 0]
    distinct = [set() for _ in bodies]
    original_arcs = [Counter(zip(body, body[1:])) for body in bodies]
    for i, row in enumerate(records["nulls"]):
        seed = 15806000 + i
        require(row["seed"] == seed, "Incorrect edge-null seed")
        rng = Random(seed)
        packets, attempts = zip(*(rebuild_null(original, rng) for original in bodies))
        require(list(attempts) == row["attempts"], "Edge-null attempt counts differ")
        used = sha256(b"".join(bytes(body) for body in packets)).hexdigest()
        require(used == row["body_labels_sha256"], "Edge-null label digests differ")
        for j, (original, packet) in enumerate(zip(bodies, packets)):
            distinct[j].add(packet[25:])
            require(packet[:25] == original[:25] and packet[-1] == original[-1],
                    "Replayed edge-null prefix or endpoint differs")
            require(Counter(packet) == Counter(original), "Replayed edge-null histogram differs")
            require(Counter(zip(packet, packet[1:])) == original_arcs[j],
                    "Replayed edge-null directed edge counts differ")
            changes = sum(a != b for a, b in zip(original, packet))
            require(changes == row["changes_by_panel"][j], "Replayed residual changes differ")
        for rule, scores in enumerate(menu.scores(packets)):
            minimum = min(scores)
            require(row["menu"][rule] == {
                "minimum_deletions": minimum,
                "survivors": scores.count(0),
                "minimizing_charts": [i for i, score in enumerate(scores) if score == minimum],
            }, "Independent edge-null scores differ")
            matches[rule] += minimum <= minima[rule]
    require(list(map(len, distinct)) == records["distinct_suffixes_by_panel"],
            "Replayed suffix diversity differs")
    for rule, observed in enumerate(records["eye"]):
        require(observed["minimum_deletions"] == minima[rule], "Independent Eye minimum differs")
        require(observed["matched_at_or_below"] == matches[rule], "Independent edge-null tally differs")
        require(observed["lower_tail"] == (1 + matches[rule]) / 200
                and observed["adjusted_lower_tail"] == min(1., (1 + matches[rule]) / 100),
                "Independent edge-null empirical tails differ")
    result = {
        "independently_rebuilt_packets": len(records["nulls"]),
        "chart_rule_comparisons": len(records["nulls"]) * 240,
        "nulls_at_or_below_eye": matches,
        "cpu_seconds": process_time() - start,
    }
    (RESULTS / "edge_replay.json").write_text(json.dumps(result) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
