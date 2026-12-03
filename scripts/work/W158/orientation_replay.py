"""Directly enumerate the alternate physical triangle orientations for W158."""

import json
import resource
from itertools import permutations, product
from pathlib import Path
from time import process_time

from scripts.work.W158.axis_replay import all_axis_reps, charts_by_signature
from scripts.work.W158.replay import (
    DIGITS, PANELS, RESULTS, compatibility, independent_eyes,
    json_read, replay_pairs, require,
)


def actual_codes(groups, order):
    transformed = []
    for panel in groups:
        cells = []
        for record in panel:
            digits = record["digits"]
            if record["type"] == "down":
                digits = [digits[i] for i in order]
            cells.append(int("".join(str(x) for x in digits), base=5))
        transformed.append(tuple(cells))

    adjacency = []
    for cells, panel in zip(transformed, groups):
        for i in range(len(cells) - 1):
            if panel[i]["row_pair"] == panel[i + 1]["row_pair"]:
                adjacency.append(tuple(5 * a + b for a, b in zip(DIGITS[cells[i]], DIGITS[cells[i + 1]])))
    return transformed, adjacency


def independent_plant_replay(receipt, orders):
    witness = json_read("axis_controls.json")["independent_axis_plant"]["body"]
    fixtures = receipt["plants"]
    points = [tuple(fixtures["axes"][axis][digit] for axis, digit in enumerate(digits))
              for digits in DIGITS]
    pools, table = compatibility(points)
    for order, encoded in zip(orders, fixtures["encoded_by_order"]):
        rebuilt = []
        for index, label in enumerate(encoded):
            digits = list(DIGITS[label])
            if fixtures["down_flags"][index]:
                digits = [digits[i] for i in order]
            rebuilt.append(int("".join(map(str, digits)), base=5))
        require(rebuilt == witness and len(set(rebuilt)) == 125, "Oriented plant labels differ")
        require(not any(replay_pairs(rebuilt, pools, table)[1]), "Oriented plant distances fail")


def screen_again(bodies, adjacency, groups, distances):
    count = [0, 0, 0]
    best = [None, None, None]
    rows = []
    # Repeated pairs and pairs with an equal coordinate give identical
    # feasibility results. The latter cannot be unit diagonals.
    tested = list(dict.fromkeys((a, b, c) for a, b, c in adjacency
                                if a // 5 != a % 5 and b // 5 != b % 5 and c // 5 != c % 5))
    for selection in product(range(10), repeat=3):
        per_layout = [0, 0, 0]
        for charts in product(*(groups[i] for i in selection)):
            x_dist, y_dist, z_dist = [distances[chart] for chart in charts]
            if any(x_dist[x] + y_dist[y] + z_dist[z] == 3 for x, y, z in tested):
                continue
            points = [tuple(charts[axis][digit] for axis, digit in enumerate(digits))
                      for digits in DIGITS]
            pools, table = compatibility(points)
            failures = [replay_pairs(body, pools, table)[1] for body in bodies]
            outcomes = [True, not any(f[0] for f in failures), not any(f[1] for f in failures)]
            for mode, ok in enumerate(outcomes):
                if ok:
                    count[mode] += 1
                    per_layout[mode] += 1
                    best[mode] = charts if best[mode] is None else min(best[mode], charts)
        rows.append(per_layout)
    return rows, [8 * number for number in count], best, len(tested)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (900, 901))
    start = process_time()
    physical = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    eyes = independent_eyes()
    records = [physical[name]["trigrams"][1:] for name in PANELS]
    require(tuple(tuple(record["value"] for record in panel) for panel in records) == eyes,
            "Rebuilt physical labels differ")
    receipt = json_read("orientation.json")
    orders = list(permutations(range(3)))
    require([tuple(row["down_order"]) for row in receipt["results"]] == orders,
            "Wrong relative order menu")
    independent_plant_replay(receipt, orders)
    reps = all_axis_reps()
    groups = charts_by_signature(reps)
    distances = {chart: tuple((a - b) ** 2 for a in chart for b in chart) for chart in reps}
    result = []
    for order, submitted in zip(orders, receipt["results"]):
        bodies, adjacency = actual_codes(records, order)
        require(len(adjacency) == 984, "Physical row adjacency count differs")
        rows, totals, best, tested = screen_again(bodies, adjacency, groups, distances)
        require(rows == submitted["layout_counts"] and totals == submitted["full_chart_passes"],
                "Independent relative-order setting count differs")
        expected = [None if chart is None else tuple(map(tuple, chart))
                    for chart in submitted["first_representatives"]]
        require(best == expected, "Reported orientation witness differs")
        result.append({"order": order, "passes": totals, "distinct_possible_unit_diagonals": tested})
        print(order, totals, flush=True)
    (RESULTS / "orientation_replay.json").write_text(json.dumps({
        "rows": result, "independent_axis_order_checks": 216000 * len(orders),
        "planted_orders": len(orders), "cpu_seconds": process_time() - start,
    }, separators=(",", ":")) + "\n")


if __name__ == "__main__":
    main()
