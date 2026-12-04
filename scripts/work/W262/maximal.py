"""Preserve both one-cell maximal cuts on every registered copy pair."""

import json
import random
from collections import Counter
from time import perf_counter, process_time

from overlap import atlas_graph, component_groups, draw_controls, slice_leg
from screen import OUT, checked_result, equal_positions, load_atlas, write_report
from shared_bound import coordinate_menu, score
from solver import CpuLimit, check_limit

COUNT = 199
SEED = "W262:maximal-cuts-v1"


def expansion(bodies, left, right, side):
    if side == "left":
        a, b = [leg["start"] - 1 for leg in (left, right)]
        if min(a, b) < 0:
            return None
    else:
        a, b = [leg["end"] for leg in (left, right)]
        if a == len(bodies[left["body"]]) or b == len(bodies[right["body"]]):
            return None
    return bodies[left["body"]][a], bodies[right["body"]][b]


def is_maximal(bodies, copies):
    for left, right in copies.values():
        u, v = [slice_leg(bodies, leg) for leg in (left, right)]
        forward, inverse = dict(zip(u, v)), dict(zip(v, u))
        for side in ("left", "right"):
            boundary = expansion(bodies, left, right, side)
            if boundary:
                a, b = boundary
                if forward.get(a, b) == b and inverse.get(b, a) == a:
                    return False
    return True


def independently_verify(bodies, copies, histograms):
    checked = 0
    for pid, (left, right) in copies.items():
        u, v = [slice_leg(bodies, leg) for leg in (left, right)]
        assert [Counter(u), Counter(v)] == histograms[pid]
        assert equal_positions(u) == equal_positions(v)
        for side in ("left", "right"):
            boundary = expansion(bodies, left, right, side)
            if boundary:
                a, b = boundary
                first = [a, *u] if side == "left" else [*u, a]
                second = [b, *v] if side == "left" else [*v, b]
                assert equal_positions(first) != equal_positions(second)
                checked += 1
    return checked


def main():
    before = perf_counter()
    entries, original = load_atlas()
    connections, roles, copies = atlas_graph(entries)
    movable = [group for group in component_groups(connections, roles) if len(group) > 1]
    histograms = {pid: [Counter(slice_leg(original, leg)) for leg in pair] for pid, pair in copies.items()}
    assert is_maximal(original, copies)
    available_cuts = independently_verify(original, copies, histograms)
    fixed = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    joint = json.loads((OUT / "shared_bound.json").read_text(encoding="utf-8"))
    menu = coordinate_menu(entries)
    thresholds = {"binary_obstructions": fixed["eye_score_range"][0],
                  "paired_maximum": joint["eye"]["maximum"]}
    rng = random.Random(SEED)
    controls = []
    for number in range(1, COUNT + 1):
        cpu = process_time()
        deadline = cpu + 2
        proposals = legal_doubles = 0
        result = {name: None for name in thresholds}
        try:
            while True:
                candidate, orders, draws = draw_controls(original, movable, rng, deadline)
                proposals += draws
                legal_doubles += 1
                if is_maximal(candidate, copies):
                    break
            assert independently_verify(candidate, copies, histograms) == available_cuts
            grades = [checked_result(slice_leg(candidate, entry["legs"][0]), deadline)
                      for entry in entries]
            result["binary_obstructions"] = sum(row["status"] == "UNSAT" for row in grades)
            result["paired_maximum"] = score(candidate, menu, deadline, replay=True)["maximum"]
            result["orders"] = orders
        except CpuLimit:
            pass
        controls.append({"packet": number, **result, "proposals_returned": proposals,
                         "no_double_proposals": legal_doubles, "cpu_seconds": process_time() - cpu})
    distributions = {name: Counter(row[name] if row[name] is not None else "UNKNOWN"
                                   for row in controls) for name in thresholds}
    ranks = {}
    for name in thresholds:
        tally = distributions[name]
        numerator = 1 + sum(count for score, count in tally.items()
                            if score != "UNKNOWN" and score >= thresholds[name])
        ranks[name] = [numerator, numerator + tally["UNKNOWN"]]
    report = {"controls": controls, "available_cuts_per_packet": available_cuts,
              "score_counts": distributions, "tail_numerators": ranks, "denominator": 1 + len(controls),
              "proposals_returned": sum(row["proposals_returned"] for row in controls),
              "no_double_proposals": sum(row["no_double_proposals"] for row in controls),
              "wall_seconds": perf_counter() - before}
    write_report("maximal.json", report, compact=True)
    print({key: value for key, value in report.items() if key != "controls"}, flush=True)


if __name__ == "__main__":
    main()
