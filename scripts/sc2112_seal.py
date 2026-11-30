"""Seal a mathematically decided calibration after the owned worker stops."""

from collections import Counter

from sc2112_run import OLD, OUT, WORK, awake, checkpoint, pin, pinned_json, read
from sc2112_search import GRID

ROLES = {"separator": "CONSISTENT", "shuffle": "REFUTED"}
LABELS = ("CONSISTENT", "REFUTED", "CAPPED", "UNRUN")


def seal_stopped():
    assert read(OUT / "STAGE1.json") is None
    panel = pinned_json(read(OLD / "STAGE2.json")["inputs"])
    rows = read(WORK / "opened-progress.json")
    ordered = [tag for tag in panel["order"] if panel["cases"][tag]["role"] in ROLES]
    assert set(rows) == set(ordered[:len(rows)])
    for tag, row in rows.items():
        item = panel["cases"][tag]
        assert (row["role"], row["input"]) == (item["role"], item["file"])
        assert row["status"] in LABELS[:-1] and row["reason"] != "AWAKE"

    totals = Counter(panel["cases"][tag]["role"] for tag in ordered)
    assert totals == {"separator": 10, "shuffle": 10}
    # Treat every uncompleted sheet and every matching terminal verdict as a
    # success even if it would be late. This upper bound is valid at any cap.
    upper_bound = dict(totals)
    for row in rows.values():
        if row["status"] != ROLES[row["role"]]:
            upper_bound[row["role"]] -= 1
    if min(upper_bound.values()) >= 8:
        raise ValueError("The completed sheets still allow the planned power bar")

    curve = {}
    for cap in GRID:
        counts = {role: dict.fromkeys(LABELS, 0) for role in ROLES}
        for tag in ordered:
            role = panel["cases"][tag]["role"]
            row = rows.get(tag)
            state = ("UNRUN" if row is None else "CAPPED" if row["cpu_s"] > cap else row["status"])
            counts[role][state] += 1
        curve[str(cap)] = counts
    checkpoint("STAGE1", status="POWER_MISS", reason="At least one cohort is bounded below 8 of 10",
               toy_receipt=pin(OUT / "TOYS.json"), truth_receipt=pin(OUT / "OPENED_AUDIT.json"),
               build=pin(OUT / "BUILD.json"), budget_chosen_cpu_s=None, max_budget_cpu_s=GRID[-1],
               curve=curve, maximum_possible_successes=upper_bound, rows=rows,
               completed_cases=dict(Counter(row["role"] for row in rows.values())),
               unscored_next_sheet=ordered[len(rows)] if len(rows) < len(ordered) else None,
               metered_sheet_cpu_s=round(sum(r["cpu_s"] for r in rows.values()), 6), eye_reads=0)
    checkpoint("STAGE2", status="SKIPPED", reason="Stage 1 did not pass", drawn=0,
               counts=dict(separator=0, shuffle=0, two_mover=0))
    checkpoint("STAGE3", status="SKIPPED", reason="Stage 2 did not pass", eye_reads=0)


if __name__ == "__main__":
    seal_stopped()
