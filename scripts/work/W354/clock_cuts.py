"""Verify reset counts by physically disjoint intervals requiring a cut."""

import json
import time
from bisect import bisect_left
from itertools import combinations

from screen import CAPS, RESULTS, inputs, matched_packet, set_cpu_limit, utc, write_receipt

BUDGET = 30


def verify_panel(tape, period, cap, previous):
    intervals = []
    for phase in range(period):
        cells = range(phase + 1, len(tape) + 1, period)
        for a, b in combinations(cells, 2):
            if abs(tape[a - 1] - tape[b - 1]) >= cap:
                intervals.append((a, b - 1))

    cuts = previous["ends"][:-1]
    assert previous["ends"][-1] == len(tape) and cuts == sorted(set(cuts))
    for left, right in intervals:
        index = bisect_left(cuts, left)
        assert index < len(cuts) and cuts[index] <= right

    latest = 0
    witnesses = []
    for left, right in sorted(intervals, key=lambda span: (span[1], span[0])):
        if left <= latest:
            continue
        endpoint = right + 1
        assert (endpoint - left) % period == 0
        assert abs(tape[endpoint - 1] - tape[left - 1]) >= cap
        witnesses.append((left, endpoint, tape[left - 1], tape[endpoint - 1]))
        latest = right
    assert len(witnesses) == len(cuts) == previous["runs"] - 1
    return {"cuts": cuts, "pair_witnesses": witnesses, "conflicting_pair_count": len(intervals)}


def check(tapes, rows, include_proofs):
    result = []
    for row in rows:
        period = row["period"]
        counts = {}
        for cap in CAPS:
            panels = [
                verify_panel(tape, period, cap, record["separate_charts"][str(cap)])
                for tape, record in zip(tapes, row["panels"])
            ]
            item = {"cuts": sum(len(panel["cuts"]) for panel in panels),
                    "conflicting_pairs": sum(panel["conflicting_pair_count"] for panel in panels)}
            if include_proofs:
                item["panel_witnesses"] = panels
            counts[cap] = item
        result.append({"period": period, "widths": counts})
    return result


def main():
    started = utc()
    cpu_start = time.process_time()
    wall_start = time.monotonic()
    set_cpu_limit(BUDGET)
    main_receipt = json.loads((RESULTS / "main.json").read_text())
    clock = json.loads((RESULTS / "clock.json").read_text())
    tapes, physical, _, hashes, _ = inputs()
    assert hashes == main_receipt["inputs"]
    controls = []
    for control in clock["histogram_controls"]:
        seed = control["seed"]
        sample, attempts = matched_packet("histogram", tapes, seed)
        assert attempts == control["attempts"]
        controls.append({"seed": seed, "table": check(sample, control["table"], False)})
    eye = check(physical, clock["eye"], True)
    result = {
        "started_utc": started, "finished_utc": utc(),
        "cpu_seconds": time.process_time() - cpu_start,
        "wall_seconds": time.monotonic() - wall_start,
        "budget_cpu": BUDGET, "eye": eye, "histogram_controls": controls,
    }
    print(write_receipt("clock_cuts.json", result))
    for cap in CAPS:
        print(cap, min(row["widths"][cap]["cuts"] for row in eye))
    print(f"{result['cpu_seconds']:.3f} CPU s / {result['wall_seconds']:.3f} wall s")


if __name__ == "__main__":
    main()
