"""Summarize the capped development run without publishing puzzle witnesses."""

from shutil import rmtree

from jp1746_checks import ARCHIVE, REPORT, record
from jp1746_solver import BASE, RUN, digest, read


def projection(state):
    """Project exhaustion from observed closed flag volume, with ideal 2x scaling."""
    if state["status"] != "CAPPED":
        return None
    samples = state["samples"]
    if len(samples) < 4:
        return dict(hours_two_workers=None, reason="fewer than four progress samples")
    # Use the latter half and reject an early burst followed by no progress.
    middle = samples[len(samples) // 2]
    total = 1 << state["flag_count"]
    closed = state["closed_mass"]
    elapsed = state["cpu_seconds"] - middle["cpu_seconds"]
    rate = (closed - middle["closed_mass"]) / max(1.0, elapsed)
    recent = samples[max(0, len(samples) - 5)]
    if rate <= 0 or closed <= recent["closed_mass"]:
        return dict(hours_two_workers=None, reason="no recent measured elimination",
                    closed_flag_assignments=closed, total_flag_assignments=total,
                    sampled_tail_cpu_seconds=round(elapsed, 2))
    awake_per_cpu_second = state["awake_seconds"] / state["cpu_seconds"]
    estimate = (total - closed) / rate * awake_per_cpu_second / 7200
    return dict(hours_two_workers=round(estimate, 3),
                reason="linear Boolean partition-volume projection with ideal two-worker scaling",
                closed_flag_assignments=closed, total_flag_assignments=total,
                sampled_tail_cpu_seconds=round(elapsed, 2))


def summarize():
    grade = read(ARCHIVE / "GRADE.json")["plants"]
    plan = read(RUN / "pilot.json")
    grades = read(REPORT / "PILOT_GRADES.json")["cases"]
    forcing_path = REPORT / "CONDITIONAL_FORCING.json"
    forcing = read(forcing_path)["cases"] if forcing_path.exists() else {}
    cases = {}
    for spec in plan["cases"]:
        label = spec["label"]
        path = BASE / label / "PROGRESS.json"
        state = read(path)
        absent = [row["letter"] for row in grade.get(label, {}).get("oracle", {}).get("absent_from_menu", [])]
        tied = set(map(int, state.get("initial_fixed_rows", {})))
        untied = set(map(int, state.get("rows_without_windows", {})))
        cells = dict(status=state["status"], reason=state.get("reason"),
                     cpu_seconds=state["cpu_seconds"],
                     root_control_cpu_seconds=state.get("root_control_cpu_seconds", 0),
                     awake_seconds=state["awake_seconds"], counters=state["counters"],
                     fixed_rows_at_start=sorted(tied), fixed_rows_without_windows=sorted(untied),
                     fixed_rows_at_stop=sorted(map(int, state.get("fixed_rows", {}))),
                     windows_new_fixed_omitted_row_ids=sorted(set(absent) & (tied-untied)),
                     archived_omitted_row_ids=absent, source_branches=state["surviving_branches"],
                     source_branch_exclusions=state["branch_exclusions"],
                     closed_flag_assignments=state["closed_mass"],
                     total_flag_assignments=1 << state["flag_count"],
                     pending_cubes=len(state["frontier"]), closed_cubes=state["closed_cubes"],
                     completed_queries=state["completed_queries"], samples=state["samples"],
                     peak_rss_bytes=state.get("peak_rss_bytes"), formula=state.get("formula"),
                     projection=projection(state), grade=grades.get(label))
        local = forcing.get(label, {})
        cells["conditional_forcing"] = local
        cells["conditional_forcing_cpu_seconds"] = round(sum(
            row[mode]["cpu_seconds"] for row in local.values() for mode in ("tied", "untied")), 3)
        total = (cells["cpu_seconds"] + cells["root_control_cpu_seconds"]
                 + cells["conditional_forcing_cpu_seconds"])
        assert total <= 1800.05, (label, total)
        cells["total_cpu_seconds"] = round(total, 3)
        cases[label] = cells
    passed = any(r.get("pass_98") for r in grades.values()) and cases["en-shuffle"]["status"] != "LEGAL_KEY"
    if passed:
        outcome = "PASS"
    elif any((case["projection"] or {}).get("hours_two_workers", 40) is not None
             and (case["projection"] or {}).get("hours_two_workers", 40) < 40
             for case in cases.values()):
        outcome = "FAIL_PROJECTED_UNDER_40"
    else:
        outcome = "FAIL_NO_UNDER_40_PROJECTION"
    record("STAGE2", status=outcome, cases=cases)


def prune_resume_test():
    # Only the task-owned kill/resume enumeration, already covered by RESUME.json.
    test = RUN / "resume-live"
    size = sum(p.stat().st_size for p in test.rglob("*") if p.is_file())
    saved = BASE / "resume-test-PROGRESS.json"
    saved.write_bytes((test / "resume17" / "PROGRESS.json").read_bytes())
    rmtree(test)
    record("RESUME_RETENTION", removed_path=str(test), removed_payload_bytes=size,
           kept_state_sha256=digest(saved), witness_sets="compared in RESUME.json before cleanup")


if __name__ == "__main__":
    import argparse

    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("action", choices=["summarize", "prune-resume-test"])
    {"summarize": summarize, "prune-resume-test": prune_resume_test}[parser.parse_args().action]()
