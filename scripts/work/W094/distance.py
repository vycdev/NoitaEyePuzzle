#!/usr/bin/env python3
"""Certify minimum anchored deletions whenever a wrap already contains a tie."""

import json
import time
from collections import Counter

from audit import equality_disposition
from followups import conflict_graph, read_menus
from screen_wraps import write_receipt
from wraps import load_inputs, maps, menu, wrap_labels

from replay import minimum_cover
from screen import optimal_deletions

COMPONENT_CAP = 16


def cover_components(edges):
    pending = set().union(*(set(edge) for edge in edges))
    components = []
    while pending:
        group = {min(pending)}
        while True:
            enlarged = group | {vertex for edge in edges if group.intersection(edge) for vertex in edge}
            if enlarged == group:
                break
            group = enlarged
        components.append(group)
        pending -= group
    return components


def anchored_distance(core, arrows, novel):
    ties = [pos for pos, (arrow, eligible) in enumerate(zip(arrows, novel)) if eligible and arrow in core]
    if not ties:
        return {"status": "no_tie"}
    forward = dict(core)
    inverse = {b: a for a, b in core}
    assert len(forward) == len(inverse) == len(core)
    forced = [pos for pos, (a, b) in enumerate(arrows)
              if (a in forward or b in inverse) and forward.get(a) != b]
    unknown = [(pos, a, b) for pos, (a, b) in enumerate(arrows) if a not in forward and b not in inverse]
    left = [a for _, a, _ in unknown]
    right = [b for _, _, b in unknown]
    internal, _ = optimal_deletions(left, right) if unknown else ([], [])
    removed = set(forced) | {unknown[i][0] for i in internal}
    assert set(ties).isdisjoint(removed)
    keep = [i for i in range(len(arrows)) if i not in removed]
    assert equality_disposition(tuple(core), [arrows[i] for i in keep], [novel[i] for i in keep]) == "hit"

    # Build edges again by equality conflicts, independent of the assignment table.
    _, forced_replay, edges = conflict_graph(core, arrows, novel)
    assert forced == forced_replay
    surviving_edges = tuple(edge for edge in edges if set(edge).isdisjoint(forced_replay))
    assert all(not removed.isdisjoint(edge) for edge in surviving_edges)
    components = cover_components(surviving_edges)
    checked = all(len(part) <= COMPONENT_CAP for part in components)
    if checked:
        cost = len(forced_replay) + sum(minimum_cover(tuple(edge for edge in surviving_edges
                                                           if edge[0] in part)) for part in components)
        assert cost == len(removed)
    return {"status": "verified" if checked else "capped", "cost": len(removed),
            "forced": forced, "deleted": sorted(removed), "tied_positions": ties,
            "component_sizes": sorted(map(len, components)), "surviving_conflicts": surviving_edges}


def controls():
    core = {(0, 7), (1, 8), (2, 9)}
    cases = (
        ([(0, 7), (1, 10)], 1),
        ([(0, 7), (1, 10), (5, 9)], 2),
        ([(0, 7), (3, 10), (3, 11), (4, 10)], 1),
        ([(3, 12), (4, 13)], None),
    )
    for arrows, expected in cases:
        assert anchored_distance(core, arrows, (True,) * len(arrows)).get("cost") == expected
    assert cover_components([(0, 1), (2, 3), (2, 4), (0, 5)]) == [{0, 1, 5}, {2, 3, 4}]
    return len(cases)


def main():
    started = time.monotonic()
    fixtures = controls()
    packet, entries = load_inputs()
    wider, _ = read_menus(packet, entries)
    trials = menu(entries) + wider
    charts = maps(packet, entries)
    assert len(trials) == 840
    counts = Counter()
    windows = Counter()
    distances = []
    for trial in trials:
        arrows = wrap_labels(packet, trial)
        core = set(charts[trial.identifier][0].items())
        result = anchored_distance(core, arrows, trial.novel)
        counts[result["status"]] += 1
        if result["status"] != "no_tie":
            group = "primary" if trial.k <= 4 else "wide"
            windows[group, result["status"], result["cost"]] += 1
            distances.append({"id": trial.key, "wrap": list(zip(trial.wrap, arrows)), **result})
    collapsed = [[name, status, cost, num] for (name, status, cost), num in sorted(windows.items())]
    summary = {"rows": len(trials), "controls": fixtures, "counts": counts, "distances": collapsed,
               "component_cap": COMPONENT_CAP, "wall_seconds": round(time.monotonic() - started, 6)}
    write_receipt("distance.json", {**summary, "rows_with_ties": distances})
    print(json.dumps(summary))


if __name__ == "__main__":
    main()
