"""Independently count near-canonical charts by explicit rank membership."""

import time
from collections import Counter
from itertools import combinations

from chart import as_mask
from near_chart import chart_graphs
from range_check import LEVELS
from routing import NAMES
from trial import RESULTS, load_eye, utc_now, write_json

CAP_SECONDS = 300


def permitted_paths(graph):
    paths = []
    for mask in range(1 << (len(graph) - 2)):
        vertices = [0, *(i for i in range(1, len(graph) - 1) if mask & (1 << (i - 1))), len(graph) - 1]
        steps = []
        for start, stop in zip(vertices, vertices[1:]):
            supports, = [choices for previous, choices in graph[stop] if previous == start]
            steps.append(supports)
        paths.append(steps)
    return paths


def has_path(panel, chart):
    return any(all(any(support & chart == support for support in step) for step in path) for path in panel)


def main():
    started = utc_now()
    begin = time.perf_counter()

    def check_time():
        if time.perf_counter() - begin > CAP_SECONDS:
            raise TimeoutError("W321 direct-membership audit exceeded fixed cap")

    values, reference = load_eye()
    graphs = [chart_graphs(values[name], reference[name][0], True, check_time)[0] for name in NAMES]
    canonical = (1 << 83) - 1
    distinct = [set(), set(), set()]
    by_group = []
    enlarged_passes = Counter()
    ordinary_chart_trials = 0
    for pos, panel_graphs in enumerate(zip(*graphs)):
        # Try the panels with fewer reset paths first to reject cheaply.
        panels = [sum((permitted_paths(graph) for graph in pair), []) for pair in panel_graphs]
        panels.sort(key=len)
        counts = [0, 0, 0]
        for distance in (0, 1, 2):
            for added in combinations(range(83, 100), distance):
                check_time()
                larger = canonical | as_mask(added)
                if not all(has_path(panel, larger) for panel in panels):
                    continue
                enlarged_passes[distance] += 1
                for dropped in combinations(range(83), distance):
                    chart = larger ^ as_mask(dropped)
                    ordinary_chart_trials += 1
                    if all(has_path(panel, chart) for panel in panels):
                        distinct[distance].add(chart)
                        counts[distance] += 1
        assert pos == len(by_group)
        by_group.append(counts)
    result = {"start_utc": started, "end_utc": utc_now(), "wall_seconds": time.perf_counter() - begin,
              "rotation_and_role_order": LEVELS, "enlarged_chart_passes_by_distance": dict(enlarged_passes),
              "ordinary_chart_trials": ordinary_chart_trials, "counts_by_group": by_group,
              "distinct_charts_by_distance": [len(charts) for charts in distinct]}
    write_json(RESULTS / "audit.json", result)
    print(result["distinct_charts_by_distance"], ordinary_chart_trials, result["wall_seconds"], flush=True)


if __name__ == "__main__":
    main()
