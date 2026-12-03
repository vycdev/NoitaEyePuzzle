"""Finite frontier for the joint membership and local placement projection."""

import hashlib
import json
from pathlib import Path
import resource
import time

from blocks import BlockModel
from coupled import EYE_LENGTHS
import screen

CPU_CAP = 930
CELL_CPU = 50
TOTALS = (42, 43, 44, 45)


def main():
    resource.setrlimit(resource.RLIMIT_CPU, (CPU_CAP, CPU_CAP))
    started, wall = time.process_time(), time.monotonic()
    menu = {total: [(first, total - 10 - first) for first in range(15, total - 24)] for total in TOTALS}
    screen.write("joint_frontier_started", {
        "utc": screen.stamp(), "process_cpu_cap_seconds": CPU_CAP, "cell_cpu_cap_seconds": CELL_CPU,
        "menu": menu, "sha256": hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),
    })
    previous = json.loads((screen.OUTPUT / "blocks.json").read_text())
    if previous["partition_support_floor"] != TOTALS[0] or any(
        row["status"] != "INFEASIBLE_PROJECTION" for row in previous["rows"]
    ):
        raise ValueError("No previous certificate for the starting frontier")
    normalized = json.loads((screen.OUTPUT / "primary.json").read_text())["normalization"]
    frames = {int(label): ticks for label, ticks in normalized["time_sets"].items()}
    labels = sorted(frames)
    model = BlockModel([frames[x] for x in labels], EYE_LENGTHS)
    rows = []
    lower, upper = TOTALS[0], None
    for total, splits in menu.items():
        statuses = []
        for budgets in splits:
            row = model.solve_cell(budgets, seconds=CELL_CPU)
            if row["witness"] is not None:
                row["witness"] = [[labels[x] for x in group] for group in row["witness"]]
            rows.append({"total": total, **row})
            statuses.append(row["status"])
            print(json.dumps({key: value for key, value in rows[-1].items()
                              if key not in ("proof", "witness", "rounds")}), flush=True)
        if lower == total and all(value == "INFEASIBLE_PROJECTION" for value in statuses):
            lower = total + 1
        if "FEASIBLE_PROJECTION" in statuses:
            upper = total
            break
    result = {
        "utc": screen.stamp(), "rows": rows, "label_order": labels, "lower": lower, "upper": upper,
        "cpu_seconds": time.process_time() - started, "wall_seconds": time.monotonic() - wall,
    }
    compact = json.dumps(result, separators=(",", ":")) + "\n"
    if len(compact.encode()) >= 1024**2:
        raise ValueError("Joint frontier exceeds the compact receipt limit")
    with (screen.OUTPUT / "joint_frontier.json").open("x", encoding="utf-8") as file:
        file.write(compact)


if __name__ == "__main__":
    main()
