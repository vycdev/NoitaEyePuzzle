"""Independently enumerate each coordinate chart and replay literal distances."""

import json
import resource
from collections import Counter
from itertools import combinations, permutations, product
from pathlib import Path
from time import process_time

from scripts.work.W158.replay import (
    DIGITS, PANELS, compatibility, grouped, independent_eyes, json_read,
    replay_pairs, require,
)


OUTPUT = Path("results/work/W158/axis_replay.json")
MODES = ("within_row_adjacent", "all_successors", "opposite_parity")


def all_axis_reps():
    charts = tuple(permutations((-2, -1, 0, 1, 2)))
    reps = [chart for chart in charts if next(x for x in chart if x) < 0]
    transported = {tuple(sign * x for x in chart) for sign in (-1, 1) for chart in reps}
    require(len(reps) == 60 and transported == set(charts), "Sign representatives lost charts")
    return reps


def charts_by_signature(reps):
    odds = tuple(combinations(range(5), 2))
    return [
        [chart for chart in reps if tuple(index for index, value in enumerate(chart) if value % 2)
         == choice]
        for choice in odds
    ]


def adjacent_pair_codes(bodies):
    raw = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    expected = []
    for name, body in zip(PANELS, bodies):
        records = raw[name]["trigrams"][1:]
        require([row["value"] for row in records] == list(body), "Row seam alignment differs")
        coded = []
        for a, b in zip(records, records[1:]):
            if a["row_pair"] != b["row_pair"]:
                continue
            coded.append(tuple(5 * d + e for d, e in zip(a["digits"], b["digits"])))
        expected.append(coded)
    return expected


def first_compatible_checks(bodies, charts, report_name):
    if charts is None:
        return None
    axes = tuple(map(tuple, charts))
    points = [tuple(axes[i][digit] for i, digit in enumerate(digits)) for digits in DIGITS]
    pools, table = compatibility(points)
    result = []
    if report_name == MODES[0]:
        for panel in adjacent_pair_codes(bodies):
            entries = []
            for code in panel:
                first = tuple(axes[i][value // 5] for i, value in enumerate(code))
                second = tuple(axes[i][value % 5] for i, value in enumerate(code))
                squared = sum((x - y) ** 2 for x, y in zip(first, second))
                require(squared != 3, "Independent selected adjacent witness fails")
                entries.append([first, second, squared])
            result.append(entries)
    else:
        rule = MODES.index(report_name) - 1
        for body in bodies:
            comparisons = []
            for stream in grouped(body, pools):
                for (i, a), (j, b) in zip(stream, stream[1:]):
                    _, opposite, squared = table[a][b]
                    if rule == 1 and not opposite:
                        continue
                    require(squared >= 4, "Independent selected full witness fails")
                    comparisons.append([i, j, points[a], points[b], squared])
            result.append(comparisons)
    return result


def direct_menu(bodies, rows, adjacency, reps):
    axis_distances = {chart: tuple((a - b) ** 2 for a in chart for b in chart) for chart in reps}
    groups = charts_by_signature(reps)
    best = [None] * len(MODES)
    seen = 0
    full_scans = 0
    support_counts = (Counter(), Counter())
    support_witnesses = ({}, {})
    require(len(rows) == 1000, "Wrong number of layout rows")
    for row, layout in zip(rows, product(range(10), repeat=3)):
        require(tuple(row[0]) == layout, "Layout row missing or misordered")
        counts = [[0] * (1 + len(bodies)) for _ in MODES]
        leave_one_out = [0] * len(bodies)
        for axes in product(*(groups[i] for i in layout)):
            first_dist, second_dist, third_dist = (axis_distances[chart] for chart in axes)
            passing_panels = []
            failing_panels = []
            for i, panel in enumerate(adjacency):
                if any(first_dist[x] + second_dist[y] + third_dist[z] == 3 for x, y, z in panel):
                    failing_panels.append(i)
                else:
                    passing_panels.append(i)
                    counts[0][i + 1] += 1
            if len(failing_panels) == 1:
                leave_one_out[failing_panels[0]] += 1
            if not failing_panels:
                counts[0][0] += 1
                leave_one_out = [v + 1 for v in leave_one_out]
                best[0] = axes if best[0] is None else min(best[0], axes)
            supported = [0, 0]
            if passing_panels:
                # Any panel with an adjacent unit diagonal already fails both
                # full tests. For every other panel, compute its full distances.
                points = [tuple(axes[i][d] for i, d in enumerate(digits)) for digits in DIGITS]
                parity = [tuple(level % 2 for level in p) for p in points]
                pools = [tuple((a + bits[0]) % 2 for a in bits[1:]) for bits in parity]
                surviving_full = [0, 0]
                for i in passing_panels:
                    full_scans += 1
                    passed = [True, True]
                    paths = {}
                    for label in bodies[i]:
                        path = paths.setdefault(pools[label], [])
                        path.append(label)
                    for path in paths.values():
                        for a, b in zip(path, path[1:]):
                            x, y, z = (5 * u + v for u, v in zip(DIGITS[a], DIGITS[b]))
                            squared = first_dist[x] + second_dist[y] + third_dist[z]
                            if squared < 4:
                                passed[0] = False
                                if parity[a] != parity[b]:
                                    passed[1] = False
                    for rule, ok in enumerate(passed):
                        counts[rule + 1][i + 1] += ok
                        surviving_full[rule] += ok
                        if ok:
                            supported[rule] |= 1 << i
                for rule, number in enumerate(surviving_full, start=1):
                    if number == len(bodies):
                        counts[rule][0] += 1
                        best[rule] = axes if best[rule] is None else min(best[rule], axes)
            for rule, mask in enumerate(supported):
                support_counts[rule][mask] += 8
                prior = support_witnesses[rule].get(mask)
                support_witnesses[rule][mask] = axes if prior is None else min(prior, axes)
            seen += 1
        require(counts == row[1] and leave_one_out == row[2],
                f"Independent axis replay disagrees for layout {layout}")
    return best, seen, full_scans, support_counts, support_witnesses


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    receipt = json_read("axis_menu.json")
    controls = json_read("axis_controls.json")
    plant = controls["independent_axis_plant"]
    points = [tuple(plant["axes"][i][d] for i, d in enumerate(digits)) for digits in DIGITS]
    require(len(plant["body"]) == len(set(plant["body"])) == 125, "Broken axis plant inventory")
    pools, relation = compatibility(points)
    require(not any(replay_pairs(plant["body"], pools, relation)[1]), "Axis plant does not replay")

    bodies = independent_eyes()
    adjacency = adjacent_pair_codes(bodies)
    rows = receipt["layout_rows"]
    reps = all_axis_reps()
    best, seen, full_scans, counts, witnesses = direct_menu(bodies, rows, adjacency, reps)
    require(seen == 216000 and seen * 8 == receipt["full_chart_count"], "Chart count differs")
    for mode, chart in zip(MODES, best):
        expected = receipt["first_joint_representative"][mode]
        require(chart == (None if expected is None else tuple(map(tuple, expected))),
                "First joint representative disagrees")
    require([[8 * sum(row[1][k][i] for row in rows) for i in range(10)] for k in range(3)]
            == receipt["full_chart_passes_joint_then_by_panel"], "Full chart pass totals differ")
    require([8 * sum(row[2][i] for row in rows) for i in range(9)]
            == receipt["adjacent_full_chart_passes_leaving_one_out"], "Panel omission totals differ")
    result = {
        "sign_representatives": seen, "layouts": len(rows), "physical_adjacent_pairs": sum(map(len, adjacency)),
        "within_row_pairs_by_panel": list(map(len, adjacency)), "full_panel_successor_replays": full_scans,
        "joint_selected_full_replays": {name: first_compatible_checks(bodies, chart, name)
                                        for name, chart in zip(MODES, best)},
        "full_mode_panel_support": [
            [[mask, count, first[mask]] for mask, count in sorted(counts_by_support.items())]
            for counts_by_support, first in zip(counts, witnesses)
        ],
        "cpu_seconds": process_time() - start,
    }
    OUTPUT.write_text(json.dumps(result, separators=(",", ":")) + "\n")
    print(json.dumps({key: value for key, value in result.items() if key not in ("joint_selected_full_replays", "full_mode_panel_support")}))


if __name__ == "__main__":
    main()
