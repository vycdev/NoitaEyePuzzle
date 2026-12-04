"""Find small joint witnesses on the complete eligible Eye overlap catalogue."""

import json
from collections import defaultdict
from itertools import combinations
from time import perf_counter, process_time

from replay import pairwise_periods
from screen import OUT, load_atlas, write_report
from shared import find_shared
from shared_bound import short_gap_bound


def joint_menu(eligible, bodies):
    cases = defaultdict(list)
    by_body = defaultdict(dict)
    for row in eligible:
        body = row["body"]
        first, second = tuple(row["first"]), tuple(row["second"])
        by_body[body][(first, second)] = row["shortest_shift"]
    for body, pairs in by_body.items():
        scopes = sorted({interval for pair in pairs for interval in pair})
        triples = [triple for triple in combinations(scopes, 3)
                   if all(pairs.get(pair) == 17 for pair in combinations(triple, 2))]
        for intervals in [*pairs, *triples]:
            origin = min(a for a, _ in intervals)
            windows = tuple((a - origin, b - origin, pairwise_periods(bodies[body][a:b]))
                            for a, b in intervals)
            cases[windows].append({"body": body, "origin": origin, "intervals": intervals})
    return cases


def solve_case(windows):
    cpu = process_time()
    deadline = cpu + 90
    shift = windows[0][2][0]
    assert all(periods[0] == shift for _, _, periods in windows)
    arms = [(a, b - shift, tuple(p - shift for p in periods if p > shift)) for a, b, periods in windows]
    lower, _ = short_gap_bound(arms, replay=True)
    found = None
    attempts = []
    for q in range(lower, 7):
        result = find_shared(windows, shift, deadline, alphabet=tuple(range(q)), min_gap=lower - 2)
        attempts.append({"alphabet_budget": q, **result})
        if result["status"] == "SAT":
            found = len(set(result["word"]))
            assert lower <= found <= q
            break
        if result["status"] == "UNKNOWN":
            break
    return {"lower_bound": lower, "witness_alphabet": found, "exact_minimum": found if found == lower else None,
            "attempts": attempts, "cpu_seconds": process_time() - cpu}


def main():
    before = perf_counter()
    _, bodies = load_atlas()
    data = json.loads((OUT / "shared_bound.json").read_text(encoding="utf-8"))
    results = []
    for windows, instances in joint_menu(data["eye"]["eligible"], bodies).items():
        result = {"windows": windows, "instances": instances, **solve_case(windows)}
        results.append(result)
        print(len(windows), "windows;", len(instances), "instances;",
              "lower/witness/exact:", result["lower_bound"], result["witness_alphabet"],
              result["exact_minimum"], "CPU seconds", result["cpu_seconds"], flush=True)
    write_report("shared_eligible.json", {"layouts": results, "wall_seconds": perf_counter() - before})


if __name__ == "__main__":
    main()
