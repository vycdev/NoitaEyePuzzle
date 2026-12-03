"""Published aggregate graph and linked opening/late graph sensitivity."""
from __future__ import annotations

from collections import Counter
import itertools
import json
import re

import slots


def ordered_pair(a, b):
    return min(a, b), max(a, b)


def adjacency_parts(edges):
    links = {i: set() for i in range(9)}
    for a, b in edges:
        links[a].add(b)
        links[b].add(a)
    parts = []
    remaining = set(links)
    while remaining:
        seen = set()
        current = [min(remaining)]
        while current:
            point = current.pop()
            if point in seen:
                continue
            seen.add(point)
            current.extend(links[point] - seen)
        parts.append((seen, sorted(len(links[i]) for i in seen)))
        remaining -= seen
    parts.sort(key=lambda part: len(part[0]))
    return parts


def identify(edges, groups):
    if len(edges) != 8:
        return False, False
    parts = adjacency_parts(edges)
    if [degrees for _, degrees in parts] != [[0], [0], [1, 1, 2], [3, 3, 3, 3]]:
        return False, False
    path, clique = parts[2][0], parts[3][0]
    linked = any(set(g) == path for g in groups) and any(
        len(g) == 3 and set(g) <= clique for g in groups)
    return True, linked


def exhaustive(edges, groups):
    possible = False
    linked = False
    if len(edges) != 8:
        return possible, linked
    for triple in itertools.combinations(range(9), 3):
        triple_edges = set(itertools.combinations(triple, 2))
        if len(triple_edges & edges) != 2:
            continue
        for quartet in itertools.combinations(set(range(9)) - set(triple), 4):
            candidate = set(ordered_pair(x, y) for x, y in itertools.combinations(quartet, 2))
            if candidate <= edges:
                possible = True
                linked |= any(set(g) == set(triple) for g in groups) and any(
                    len(g) == 3 and set(g) <= set(quartet) for g in groups)
    return possible, linked


def published_summary():
    path = slots.ROOT / "notes/EYE_PASSAGE_CONTEXT_ATLAS_20261029.md"
    note = path.read_text()
    keys = {name: index for index, name in enumerate(slots.NAMES)}
    prefix_counts = {}
    passage_count = Counter()
    zero_count = Counter()
    all_intervals = set()
    for line in note.splitlines():
        if not re.match(r"^\| P\d\d \|", line):
            continue
        cols = [c.strip() for c in line.strip("|").split("|")]
        row_id, intervals = cols[:2]
        if intervals.isdecimal():
            prefix_counts[row_id] = int(intervals)
            continue
        match = re.fullmatch(r"(\w+) \[(\d+),(\d+)\) / (\w+) \[(\d+),(\d+)\)", intervals)
        assert match is not None
        a, start_a, end_a, b, start_b, end_b = match.groups()
        start_a, start_b, end_a, end_b = map(int, (start_a, start_b, end_a, end_b))
        offset, length, _, literal = cols[2:6]
        assert int(offset) == start_b - start_a != 0
        assert int(length) == end_a - start_a == end_b - start_b
        assert 25 <= int(length) <= 34 and min(start_a, start_b) >= 28
        pair = ordered_pair(keys[a], keys[b])
        passage_count[pair] += 1
        if int(literal) == 0:
            zero_count[pair] += 1
        all_intervals.add(row_id)

    assert len(all_intervals) == 18 and all_intervals == set(prefix_counts)
    known_groups = [(0, 1, 2), (6, 7, 8)]
    edges = set(passage_count)
    assert identify(edges, known_groups) == exhaustive(edges, known_groups) == (True, True)
    def named(counts):
        return [[slots.NAMES[i], slots.NAMES[j], n] for (i, j), n in sorted(counts.items())]
    return {"candidate_rows": sum(passage_count.values()), "candidate_pairs": len(edges),
            "zero_literal_rows": sum(zero_count.values()), "zero_literal_pairs": len(zero_count),
            "pair_candidate_counts": named(passage_count),
            "pair_zero_literal_counts": named(zero_count),
            "body_pair_prefix_depths_by_row": sorted(Counter(prefix_counts.values()).items())}


def controls():
    clique = set(itertools.combinations(range(3, 7), 2))
    good = {(0, 1), (0, 2)} | clique
    groups = [(0, 1, 2), (4, 5, 6)]
    perm = [8, 1, 3, 7, 6, 2, 0, 4, 5]
    checks = [
        (good, groups, (True, True)),
        ({ordered_pair(perm[i], perm[j]) for i, j in good},
         [tuple(perm[i] for i in g) for g in groups], (True, True)),
        (good, [(0, 1, 2, 8), (4, 5, 6)], (True, False)),
        (good, [(0, 1, 2), (4, 5, 8)], (True, False)),
        ((good - {(3, 4)}) | {(0, 3)}, groups, (False, False)),
        (good | {(1, 2)}, groups, (False, False)),
    ]
    for edges, classes, expected in checks:
        assert identify(edges, classes) == exhaustive(edges, classes) == expected
    return len(checks)


def tally(rows):
    graph = linked = 0
    for edges, groups in rows:
        classified = identify(edges, groups)
        assert classified == exhaustive(edges, groups)
        graph += classified[0]
        linked += classified[1]
    return {"packets": len(rows), "graph": graph, "linked": linked}


def main():
    report = {"published": published_summary(), "synthetic_controls": controls(), "cohorts": {}}
    grouped = {}
    for family in ("primary", "followups", "banks"):
        receipt = json.loads((slots.RESULTS / f"{family}.json").read_text())
        for arm, scores in receipt["scores"].items():
            grouped[family, arm] = {r["proposal"]: r["groups"] for r in scores}
            report["cohorts"][f"{family}/{arm}"] = tally([
                ({(i, j) for i, j, records in row["pair_witnesses"] if "nonliteral" in records},
                 row["groups"])
                for row in scores
            ])
    for arm, rows in json.loads((slots.RESULTS / "tail.json").read_text())["scores"].items():
        parent_arm = "correlated" if arm == "rerendered" else arm
        report["cohorts"][f"zero_literal/{arm}"] = tally([
            ({(w[0], w[1]) for w in row["first_zero_witnesses"]},
             grouped["followups", parent_arm][row["proposal"]])
            for row in rows
        ])
    slots.save_json(slots.RESULTS / "topology.json", report)
    print(json.dumps(report, indent=2))


if __name__ == "__main__":
    main()
