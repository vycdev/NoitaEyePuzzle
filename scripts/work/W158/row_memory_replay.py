"""Literal simulation of each integer memory age on the orientation survivors."""

import json
import resource
from pathlib import Path
from time import process_time

from scripts.work.W158.orientation_replay import actual_codes
from scripts.work.W158.replay import (
    DIGITS, PANELS, RESULTS, compatibility, independent_eyes, json_read, require,
)


def simulate(bodies, row_paths, axes, age):
    points = [tuple(axes[i][d] for i, d in enumerate(digits)) for digits in DIGITS]
    pools, table = compatibility(points)
    violations = ([], [])
    for panel, body in enumerate(bodies):
        path = row_paths[panel]
        groups = {}
        for i, label in enumerate(body):
            groups.setdefault((path[i], pools[label]), []).append(i)
        for positions in groups.values():
            for i, j in zip(positions, positions[1:]):
                if age is not None and j - i > age:
                    continue
                _, opposite, squared = table[body[i]][body[j]]
                if squared < 4:
                    record = [j - i, panel, i, j, squared]
                    violations[0].append(record)
                    if opposite:
                        violations[1].append(record)
    return violations


def verify_fixtures(receipt):
    require(len(receipt["fixtures"]) == 18, "Incorrect controlled memory fixture count")
    for fixture in receipt["fixtures"]:
        order = fixture["order"]
        synthetic = [{"digits": DIGITS[label], "type": "down" if down else "up", "row_pair": row}
                     for label, down, row in zip(fixture["body"], fixture["down"], fixture["paths"])]
        bodies, _ = actual_codes((synthetic,), order)
        path = [fixture["paths"]]
        expected = fixture["first_bad_age"]
        for age in (1, 2, None):
            failed = simulate(bodies, path, receipt["fixture_axes"], age)
            must_fail = expected is not None and (age is None or age >= expected)
            require([bool(arm) for arm in failed] == [must_fail, must_fail], "Fixture age differs")


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (300, 301))
    start = process_time()
    receipt = json_read("row_memory.json")
    verify_fixtures(receipt)
    eyes = independent_eyes()
    raw = json.loads(Path("data/derived/messages.json").read_text())["messages"]
    panels = [raw[name]["trigrams"][1:] for name in PANELS]
    require(tuple(tuple(cell["value"] for cell in panel) for panel in panels) == eyes,
            "Memory replay physical labels differ")
    paths = [[cell["row_pair"] for cell in panel] for panel in panels]
    max_row = max(path.count(row) for path in paths for row in set(path))
    origin = json_read("orientation.json")
    expected = sum(row["full_chart_passes"][0] for row in origin["results"])
    require(len(receipt["settings"]) == expected, "Wrong settings count")
    seen = set()
    for setting in receipt["settings"]:
        order = tuple(setting["down_order"])
        axes = tuple(map(tuple, setting["axes"]))
        require(set(order) == {0, 1, 2} and all(set(chart) == set(range(-2, 3)) for chart in axes),
                "Malformed row-memory chart")
        require((order, axes) not in seen, "Duplicate row-memory chart")
        seen.add((order, axes))
        bodies, _ = actual_codes(panels, order)
        by_age = [simulate(bodies, paths, axes, age) for age in range(1, max_row + 1)]
        infinite = simulate(bodies, paths, axes, None)
        require(not by_age[0][1], "A submitted setting fails the weaker adjacency requirement")
        for rule in range(2):
            first = min(infinite[rule], default=None)
            require(first == setting["first_failures"][rule], "Shortest within-row violation differs")
            observed = [h for h, row in enumerate(by_age, 1) if not row[rule]]
            largest = None if not infinite[rule] else max(observed, default=0)
            require(largest == setting["maximum_age"][rule], "Literal memory simulation differs")
    for row in origin["results"]:
        require(sum(order == tuple(row["down_order"]) for order, _ in seen) == row["full_chart_passes"][0],
                "Missing orientation order candidate")
    result = {
        "literal_charts": expected, "integer_horizons": max_row,
        "simulations_including_unlimited": expected * (max_row + 1),
        "controls": len(receipt["fixtures"]), "cpu_seconds": process_time() - start,
    }
    (RESULTS / "row_memory_replay.json").write_text(json.dumps(result) + "\n")
    print(json.dumps(result))


if __name__ == "__main__":
    main()
