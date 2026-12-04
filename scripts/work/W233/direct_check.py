"""Independent W131 full-menu replay on 27 exact registered omission sets."""

import argparse
from collections import Counter
from time import monotonic
import resource

from w233 import (IDS, MENU, Budget, Packet, branch_choice, check_subinterval, eye_menu,
                  execute, input_csv, read, save, trial, RESULTS)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cpu", type=float, required=True)
    args = parser.parse_args()
    budget = Budget(args.cpu)
    wall = monotonic()
    expected, groups, _, _, _, _, metadata = eye_menu()
    registered, digest = input_csv()
    assert digest == metadata["csv_sha256"] and registered == expected.physical
    packet = Packet(83, registered)
    exact = read(RESULTS / "coverage.json")
    assert all(not row["unknown"] and not row["witness"] for row in exact["counts"])
    arms = set(groups)
    for base, group in groups.items():
        nontriangle = sorted(branch_choice(base, cut) for cut in group["cuts"] if cut not in group["inferred"])
        assert len(nontriangle) >= 2
        arms.update((nontriangle[0], nontriangle[-1]))
    assert Counter(map(len, arms)) == {2: 9, 3: 18}
    summary = {"input": metadata, "branches": [], "menu": MENU,
               "scheduled": sorted(arms, key=lambda x: (len(x), x))}
    counts = Counter()
    remaining_types = set(range(len(packet.types)))
    for branch in summary["scheduled"]:
        data = {"omitted": branch, "next": 0, "literal_cells": 0, "caps": []}
        summary["branches"].append(data)
        kept = remaining_types - set(branch)
        triangles = [tri for tri in metadata["composition_anchors"] if set(tri) <= kept]
        assert len(triangles) >= 2
        data["composition_anchors"] = triangles[:2]
        while data["next"] < MENU and budget.remaining > 2.2:
            begin = data["next"]
            end = min(begin + 65536, MENU)
            option = (False, 0, MENU)
            payload = trial("audit", packet, branch, {-1: option}, begin, end, triangle=True,
                            direct=True, reverse=True)
            result = execute(payload, {"audit": (packet, branch)}, budget,
                             budget.remaining - 2)["audit"]
            row = result["choices"][-1]
            check_subinterval(row, option, begin, result["next"])
            assert row["row_cells"] == result["row_sums"] == result["zero_rows"] == 0
            assert begin <= result["next"] <= end and result["processed"] == result["next"] - begin
            data["literal_cells"] += row["literal_cells"]
            data["next"] = result["next"]
            data["caps"].extend(row["caps"])
            counts["literal_cells"] += row["literal_cells"]
            counts["capped_cells"] += len(row["caps"])
            if "witness" in row:
                from w233 import validate_chart
                data["witness"] = row["witness"]
                data["physical_replay"] = validate_chart(expected, branch, row["witness"])
                data["ordinal"] = row["first_positive"]
            summary.update(cpu_seconds=budget.used, wall_seconds=monotonic() - wall, totals=counts)
            save("direct", summary)
            if data["next"] < end or "witness" in data:
                break
        complete = data["next"] == MENU and not data["caps"] and "witness" not in data
        if complete:
            counts["fully_excluded_branches"] += 1
        summary.update(cpu_seconds=budget.used, wall_seconds=monotonic() - wall, totals=counts)
        save("direct", summary)
        print("direct", branch, data["next"], "of", MENU, "CPU", round(budget.used, 3), flush=True)
        if data["next"] < MENU or "witness" in data:
            break
    print(dict(counts), "child peak RSS", resource.getrusage(resource.RUSAGE_CHILDREN).ru_maxrss, flush=True)


if __name__ == "__main__":
    main()
