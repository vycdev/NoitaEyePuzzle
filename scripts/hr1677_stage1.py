"""Run two answer-free activity probes and bound the three oracle ladders."""

from collections import Counter
import os

from ft1578_runtime import Child, awake, pin, read, write
from hr1677_common import OUT, PILOT, WORK, begin, checkpoint, paths
from nj1606_common import setup

SUCCESS = {"PLANTED_RAW", "PLANTED_USED_ROWS"}


def launch(name, cube, cap, *options):
    target = WORK / "solver" / f"{name}.snapshot.json"
    packet, root, _ = paths(PILOT)
    child = Child("hr1677_diagnostic.py", lambda start: (
        packet, root, cube, target, start, cap, os.getpid(), *options),
        target.with_suffix(".log"), cap)
    timing = child.wait()
    snapshot = read(target) or {}
    status = snapshot.get("status", "ERROR")
    if timing["watchdog"] == "memory":
        status = "MEMORY_CAP"
    if timing["watchdog"] == "time":
        status = "TIME_CAP"
    if timing["returncode"] and timing["watchdog"] is None:
        status = "ERROR"
    fields = ("oracle_only", "rows", "path", "sat", "probe_awake_s", "rank", "raw_planted_key",
              "inactive_rows_filled", "telemetry", "prefix_models", "unreadable_prefix_models")
    return dict(status=status, timing=timing, **{k: snapshot[k] for k in fields if k in snapshot},
                snapshot=pin(target) if snapshot else None, log=pin(target.with_suffix(".log")))


def main():
    setup(WORK / "tmp")
    end = begin(1, 2400)
    baseline = read(WORK / "solver/baseline.snapshot.json")
    historical = read(WORK / "solver/1668-pilot.snapshot.json")
    if baseline["status"] not in {"REPRODUCED", "TIME_CAP"}:
        raise ValueError("The stock baseline did not produce a usable checkpoint")
    historical_cubes = {tuple(p["path"]): p["literals"] for p in historical["open_frontier"]}
    target = []
    for piece in baseline["open_sizes"]:
        if tuple(piece["path"]) not in historical_cubes:
            continue
        assert piece["literals"] == historical_cubes[tuple(piece["path"])]
        slot = "-".join(map(str, piece["path"]))
        cube = WORK / "solver" / f"piece-{slot}.json"
        write(cube, {k: piece[k] for k in ("path", "literals")} |
              {"formula_sha256": baseline["formula_sha256"]})
        target.append((slot, cube, piece["contains_plant"]))
    assert len(target) == 2 and sum(row[2] for row in target) == 1
    plant = next(cube for _, cube, present in target if present)
    # Run answer-free measurement first in fresh processes that only see the cube.
    activity = {}
    for slot, cube, _ in target:
        activity[slot] = launch(f"activity-{slot}", cube, min(345, end-awake()-120),
                                "--probe-seconds", 300)
        checkpoint("STAGE1_ACTIVITY", status="MEASURED", probes=activity)
        assert activity[slot]["status"] in {"TIME_CAP", "EXHAUSTED", "REPLAY", "MEMORY_CAP"}
        assert not activity[slot]["oracle_only"] and activity[slot]["rank"] is not None

    packet, _, answer = paths(PILOT)
    data = read(packet)
    draws = [x for body in data["crib"] for x in body if x is not None]
    counts = Counter(draws)
    rows = set(range(data["a"])) - set(dict(data["moves"]))
    first = [x for x in dict.fromkeys(draws) if x in rows]
    orders = {
        "frequency": sorted(rows, key=lambda x: (-counts[x], x)),
        "first_use": first + sorted(rows - set(first)),
        "reverse_frequency": sorted(rows, key=lambda x: (counts[x], x)),
    }
    tested = {}
    attempts = []

    def trial(label, n):
        ordered = orders[label][:n]
        selected = tuple(sorted(ordered))
        if selected not in tested:
            if end-awake() < 121:
                return False
            ident = f"oracle-{len(attempts):02d}-{label}-{n}"
            result = launch(ident, plant, 120, "--answer", answer, "--rows", *selected)
            tested[selected] = result
            attempts.append(dict(first_order=label, dose=n, order_prefix=ordered, **result))
            checkpoint("STAGE1_PROGRESS", status="ORACLE_ONLY", attempts=attempts, orders=orders)
            assert result["status"] in SUCCESS | {"TIME_CAP", "MEMORY_CAP"}
        return True

    # All variable rows provide an exact-key positive control. The zero-dose
    # control is shared. Probe a middle rung early in all three orders.
    trial("frequency", len(rows))
    trial("frequency", 0)
    for n in (8, 4, 16, 2, 1, 12, 20):
        for label, order in orders.items():
            known = [i for i in range(n)
                     if tested.get(tuple(sorted(order[:i])), {}).get("status") in SUCCESS]
            if not known:
                trial(label, n)

    def successful(label, raw=False):
        statuses = {"PLANTED_RAW"} if raw else SUCCESS
        order = orders[label]
        return [n for n in range(len(order)+1)
                if tested.get(tuple(sorted(order[:n])), {}).get("status") in statuses]

    # Test skipped smaller doses in ascending order before recording a
    # minimum. Runtime need not be monotonic with more assumptions.
    for n in range(len(rows)):
        for label in orders:
            high = min(successful(label), default=len(rows))
            if n < high:
                trial(label, n)

    # Once the used-row question is covered, measure the immediate raw-key
    # boundary from above. Preserve any untested gaps explicitly.
    for n in range(len(rows)-1, -1, -1):
        for label in orders:
            if n < min(successful(label, raw=True), default=len(rows)):
                trial(label, n)

    summary = {}
    for label, order in orders.items():
        sizes = [n for n in range(len(order)+1) if tuple(sorted(order[:n])) in tested]
        summary[label] = dict(order=order, tested_sizes=sizes)
        for kind, raw in (("used", False), ("raw", True)):
            low = min(successful(label, raw=raw), default=None)
            summary[label][kind] = dict(smallest_observed=low, rows=order[:low] if low is not None else [],
                                        untested_smaller=[n for n in range(low or 0) if n not in sizes])
    assert awake() < end
    checkpoint("STAGE1", status="COMPLETE_WITH_BOUNDED_PROBES", oracle_only=True, activity=activity,
               plant_path=read(plant)["path"], planted_unused_rows=sorted(rows-set(first)),
               attempts=attempts, oracle_minima=summary,
               probe_cpu_seconds=sum(r["timing"]["cpu_seconds"] for r in [*attempts, *activity.values()]))


if __name__ == "__main__":
    main()
