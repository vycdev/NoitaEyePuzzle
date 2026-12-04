"""Necessary chart-free transport constraints for a single optional three-letter slot."""

from collections import Counter, defaultdict
from itertools import combinations
from random import Random
import string
import time

import replay
import screen


MAX_SWAPS = 3
AFTER_SLOT = 12


def audit(pairs):
    graph = defaultdict(set)
    moves = {}
    for index, (left, right) in enumerate(pairs):
        graph[left].add(right)
        graph[right].add(left)
        if left != right:
            edge = tuple(sorted((left, right)))
            moves.setdefault(edge, []).append((index, left))
    move_labels = len({label for edge in moves for label in edge})
    graph_conflict = sorted(vertex for vertex, mates in graph.items() if len(mates) > 1)
    orientation_conflicts = [
        (earlier, later) for visits in moves.values()
        for (earlier, first), (later, second) in zip(visits, visits[1:]) if first == second
    ]
    checks = {
        "involution": not graph_conflict,
        "swap_budget": len(moves) <= MAX_SWAPS,
        "alternating_orientation": not orientation_conflicts,
    }
    count = len(set(pairs))
    parallel = list(set(pairs))
    # Compare both orientations of each observed edge directly, without adjacency lists.
    conflicts = any(a == c and b != d or a == d and b != c or b == c and a != d or b == d and a != c
                    for (a, b), (c, d) in combinations(parallel, 2))
    required_pairs = sum(a < b or (b, a) not in pairs for a, b in parallel if a != b)
    assert checks["involution"] == (not conflicts)
    assert sum(a == b for a, b in parallel) + sum(len(visits) > 0 for visits in moves.values()) <= count
    assert required_pairs == len(moves)
    assert move_labels == len({a for a, b in pairs if a != b} | {b for a, b in pairs if a != b})
    # Project each nonfixed pair onto its own grouped visits, by scanning the raw list.
    replay_conflicts = []
    for a, b in combinations(sorted(graph), 2):
        visits = [(i, u == a) for i, (u, v) in enumerate(pairs) if (u == a and v == b) or (u == b and v == a)]
        replay_conflicts.extend((i, j) for (i, ori), (j, next_ori) in zip(visits, visits[1:]) if ori == next_ori)
    assert sorted(orientation_conflicts) == sorted(replay_conflicts)
    return {"checks": checks, "compatible": all(checks.values()), "distinct_nonfixed_pairs": len(moves),
            "moved_labels": move_labels, "graph_conflict_labels": graph_conflict,
            "orientation_witnesses": orientation_conflicts}


def depth_pairs(bodies, coords, width):
    (left_body, left_start), (right_body, right_start) = coords
    left_end, right_end = left_start + width, right_start + width
    assert 0 <= left_start < left_end <= len(bodies[left_body])
    assert 0 <= right_start < right_end <= len(bodies[right_body])
    return list(zip(bodies[left_body][left_start:left_end], bodies[right_body][right_start:right_end]))


def shifted(bodies, positions):
    rows = {}
    for layout, legs in positions:
        prefix = depth_pairs(bodies, legs, 10)
        coords = tuple((name, start + gap) for (name, start), gap in zip(legs, (10, 13)))
        continuation = depth_pairs(bodies, coords, AFTER_SLOT)
        key = tuple(map(tuple, legs))
        record = rows.setdefault(key, {"layouts": [], "prefix_equal": all(a == b for a, b in prefix),
                                       "prefix_equal_cells": sum(a == b for a, b in prefix),
                                       "prefix_same_start_run": next((i for i, (a, b) in enumerate(prefix) if a != b), 10),
                                       "coordinates": coords, **audit(continuation)})
        record["layouts"].append(layout)
    return list(rows.values())


def original_atlas(bodies):
    # Reconstruct printed lengths from the independent endpoint parser too.
    rows, subwindows = [], {}
    path = screen.ATLAS.read_text().split("## Passage table", 1)[1].split("## Context termination table", 1)[0]
    widths = {fields[0].strip(): int(fields[3]) for line in path.splitlines()
              if line.startswith("| P") for fields in [line.strip("|").split("|")]}
    for id_, a, b in screen.atlas_rows():
        width = widths[id_]
        rows.append({"layout": id_, "coordinates": (a, b), "width": width,
                     **audit(depth_pairs(bodies, (a, b), width))})
        for offset in range(width - AFTER_SLOT + 1):
            coords = ((a[0], a[1] + offset), (b[0], b[1] + offset))
            if coords not in subwindows:
                subwindows[coords] = {"layouts": [], "coordinates": coords,
                                      **audit(depth_pairs(bodies, coords, AFTER_SLOT))}
            subwindows[coords]["layouts"].append(id_)
    return rows, list(subwindows.values())


def qualification():
    controls = []
    suffix_sets = ("DDEEFFGGHHII", "AADDEEFFGGHH", "AABBCCDDEEFF")
    for case in range(24):
        generator = Random(258600 + case)
        background = "".join(generator.choices(string.ascii_uppercase[3:], k=10))
        letters = suffix_sets[case // 8]
        suffix = "".join(generator.sample(letters, len(letters)))
        short, long = background + suffix, background + "ABC" + suffix
        sample = generator.sample(screen.LABELS, 52)
        chart = {f"{letter}{phase}": sample[2 * index + phase]
                 for index, letter in enumerate(string.ascii_uppercase) for phase in (0, 1)}
        encoded = [
            [chart[letter + str(phase)] for letter, phase in screen.tags_for(source, "occurrence")]
            for source in (short, long)
        ]
        for source, solution in zip((short, long), encoded):
            assert solution == [chart[letter + str(source[:i].count(letter) % 2)] for i, letter in enumerate(source)]
            assert screen.clean(solution)
        assert encoded[0][:10] == encoded[1][:10]
        result = audit(list(zip(encoded[0][10:], encoded[1][13:])))
        assert result["compatible"] and result["distinct_nonfixed_pairs"] == (0, 1, 3)[case // 8]
        controls.append(result)
    negative_pairs = {
        "three_cycle": [(0, 1), (1, 2), (2, 0)] + [(i, i) for i in range(3, 12)],
        "four_swaps": [(i, i ^ 1) for i in range(8)] + [(i, i) for i in range(8, 12)],
        "orientation_repeat": [(0, 1), (2, 2), (0, 1), (1, 0)] + [(i, i) for i in range(3, 11)],
        "fixed_and_swapped": [(0, 0), (2, 2), (1, 0)] + [(i, i) for i in range(3, 12)],
    }
    negative = {kind: {"pairs": pairs, **audit(pairs)} for kind, pairs in negative_pairs.items()}
    for kind, fails in [("three_cycle", "involution"), ("four_swaps", "swap_budget"),
                        ("orientation_repeat", "alternating_orientation"), ("fixed_and_swapped", "involution")]:
        assert not negative[kind]["compatible"] and not negative[kind]["checks"][fails]
    for record in negative.values():
        assert len(record["pairs"]) == AFTER_SLOT and all(screen.clean(leg) for leg in zip(*record["pairs"]))
    return {"positive_counts_by_observed_swaps": Counter(item["distinct_nonfixed_pairs"] for item in controls),
            "negative_controls": negative}


def summarize(rows):
    return {
        "nominal": sum(len(row.get("layouts", [None])) for row in rows),
        "unique": len(rows),
        "pass_counts": {key: sum(row["checks"][key] for row in rows) for key in rows[0]["checks"]},
        "compatible": sum(row["compatible"] for row in rows),
        "moved_range": [min(row["moved_labels"] for row in rows), max(row["moved_labels"] for row in rows)],
        "required_swap_range": [min(row["distinct_nonfixed_pairs"] for row in rows),
                                max(row["distinct_nonfixed_pairs"] for row in rows)],
        "full_prefix_equal": sum(row.get("prefix_equal", False) for row in rows),
        "max_initial_equal_prefix": max(row.get("prefix_same_start_run", 0) for row in rows),
    }


def main():
    started = time.monotonic()
    controls = qualification()
    bodies = replay.physical()
    original_180 = shifted(bodies, replay.atlas_placements())
    expanded_900 = shifted(bodies, replay.atlas_placements(independent=True))
    atlas, core_subwindows = original_atlas(bodies)
    arms = {"registered_short_long": original_180, "independent_short_long": expanded_900,
            "unchanged_atlas": atlas, "atlas_subwindows": core_subwindows}
    screen.dump(screen.RESULTS / "transport.json", {
        "controls": controls,
        "summary": {name: summarize(rows) for name, rows in arms.items()},
        "rows": arms,
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
