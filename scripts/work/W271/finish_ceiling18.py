"""Use the independently qualified necessary-mask cover on the late 37-cycle anchors."""

import time

from center_supports import SecondLabelCover, load, qualify
from decide48 import cpu
from geometry import CELL_SECONDS, RESULTS, frame, prior, read_json, write_receipt
from marginal48 import ranking


def main():
    before, wall = cpu(), time.monotonic()
    stage = read_json(RESULTS / "ceiling18_marginals.json")
    decision = read_json(RESULTS / "decision.json")
    saved, = [row for row in stage["tested"] if row["index"] == 3]
    if (saved["status"] != "UNKNOWN" or saved["primary"]["status"] != "UNKNOWN"
            or saved["independent"]["status"] != "EXHAUSTED"
            or [10, 20, 18] not in decision["open_frontier"]):
        return
    routine = load(build=False)
    controls = qualify(routine)
    times, _, _, digest = frame()
    if any(row["frame_sha256"] != digest for row in (stage, decision)):
        raise ValueError("37-cycle continuation changes the physical demand tape")
    period, cap = 37, 18
    labels = ranking(times, times, period)
    model = SecondLabelCover([times[x] for x in labels], period)
    prior_cpu = decision["allocations"][3]["charged_cpu_seconds"]
    allowed = CELL_SECONDS - prior_cpu
    start = cpu()
    deadline = time.process_time() + allowed - 0.1
    complete = [row for row in saved["primary"]["anchors"] if row["status"] == "EXHAUSTED"]
    if len(complete) != 32:
        raise ValueError("Continuation has a different admitted first-anchor prefix")
    rows = []
    limit = len(labels) - period + 1
    for anchor in range(len(complete), limit):
        if time.process_time() >= deadline:
            break
        result = model.anchor(routine, anchor, cap, 1, deadline, matching_direction=0)
        rows.append(result)
        if result["status"] == "MARGINAL_WITNESS":
            raise ValueError("The continuation contradicts completed alternate exhaustion")
        if result["status"] != "EXHAUSTED":
            break
    cell_cpu = cpu() - start
    accepted = (len(complete) + len(rows) == limit and cell_cpu <= allowed
                and all(row["status"] == "EXHAUSTED" for row in rows))
    write_receipt("continued_ceiling18", {
        "status": "EXCLUDED_SPLIT" if accepted else "UNKNOWN", "index": 3, "length": period,
        "ceiling": cap, "frame_sha256": digest, "controls": controls,
        "retained_complete_anchors": len(complete), "continued": rows,
        "cpu_seconds": cell_cpu, "aggregate_followup_allowance": allowed,
        "setup_and_control_cpu_seconds": cpu() - before - cell_cpu,
        "wall_seconds": time.monotonic() - wall, "utc": prior.placement.stamp(),
    })


if __name__ == "__main__":
    main()
