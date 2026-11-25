"""Continue memory-capped joint searches under the original case ceilings."""

from pathlib import Path
from time import sleep
from unittest.mock import patch

from ft1578_runtime import Child, RSS_LIMIT, environment, interruptible, task_info
from jl1751_exactness import check
from jl1751_run import REPORT, WORK, awake, checkpoint, deadline, pin, read, sync_write
import jl1751_ladder as ladder


WORKER_OVERHEAD_RESERVE = 20


def metered_worker(entry, arguments, output, budget, end):
    output.mkdir(parents=True, exist_ok=True)
    timing = output / "WORKER.json"
    if not timing.exists():
        log = output / "worker.log"
        search_budget = max(.1, budget - WORKER_OVERHEAD_RESERVE)
        child = Child(entry, (*arguments, search_budget, end), log, max(.1, end - awake()))
        try:
            while True:
                _, cpu, threads = task_info(child.proc.pid)
                stop = "threads" if threads > 1 else "time" if cpu is not None and cpu >= budget + .5 else None
                receipt = child.poll(stop)
                if receipt:
                    break
                sleep(.25)
        finally:
            if child.result is None:
                child.poll("interrupted")
            sync_write(timing, child.result)
    return read(timing)


def isolated(label, packet, root, proposal, budget, end):
    label += "-shared"
    output = WORK / "joint" / label
    summary = output / "SUMMARY.json"
    receipt = metered_worker("jl1751_joint_worker.py", (label, packet, root, proposal or "-"), output, budget, end)
    if summary.exists():
        result = read(summary)
    else:
        assert receipt["watchdog"] in ("memory", "time"), (label, receipt, (output / "worker.log").read_text())
        progress = output / "PROGRESS.json"
        state = read(progress) if progress.exists() else {}
        result = dict(status="CAPPED", reason=receipt["watchdog"], cpu_seconds=receipt["cpu_seconds"],
                      initial_fixed_rows=state.get("initial_fixed_rows"), surviving_branches=state.get("surviving_branches"),
                      completed_queries=state.get("completed_queries"), counters=state.get("counters"))
    witness = output / "witness_0.json"
    return result | dict(scratch_label=label, child_cpu_seconds=receipt["cpu_seconds"],
                         child_peak_rss_bytes=receipt["peak_rss_bytes"],
                         worker_watchdog=receipt["watchdog"], worker=pin(output / "WORKER.json")), (
                             read(witness)["key"] if result["status"] == "LEGAL_KEY" and witness.exists() else None
                         )


def isolated_oracle(label, paths, proposal, joint, meter, end):
    output = WORK / "oracle" / label
    result_path = output / "RESULT.json"
    budget = meter.remaining() - ladder.SAFETY_MARGIN
    if budget < 3:
        _, split = ladder.proposal_split(paths, proposal)
        return split | dict(conditional_status="CPU_CAP")
    worker = metered_worker("jl1751_oracle_worker.py", (label, *paths, proposal or "-", result_path),
                            output, budget, end)
    meter.charged += worker["cpu_seconds"]
    if result_path.exists():
        result = read(result_path)
    else:
        assert worker["watchdog"] in ("time", "memory"), (label, worker, (output / "worker.log").read_text())
        truth, result = ladder.proposal_split(paths, proposal)
        state_path = WORK / "joint" / joint["scratch_label"] / "PROGRESS.json"
        state = read(state_path) if state_path.exists() else {}
        tied = sorted(int(x) for x, row in (joint.get("initial_fixed_rows") or {}).items()
                      if row == truth["T"][int(x)])
        without_windows = state.get("rows_without_windows")
        untied = (sorted(int(x) for x, row in without_windows.items() if row == truth["T"][int(x)])
                  if without_windows is not None else None)
        result.update(planted_rows_fixed_at_root_with_windows=tied,
                      planted_rows_fixed_at_root_without_windows=untied,
                      planted_rows_fixed_at_root_by_windows=sorted(set(tied)-set(untied)) if untied is not None else None,
                      conditional_status="CAPPED", conditional_pairs={}, conditional_rows_forced_by_windows=[])
    return result | dict(worker_cpu_seconds=worker["cpu_seconds"], worker_watchdog=worker["watchdog"])


def memory_bound(label):
    path = WORK / "joint" / label / "PROGRESS.json"
    if not path.exists():
        return False
    state = read(path)
    return state["status"] == "CAPPED" and state.get("peak_rss_bytes", 0) > RSS_LIMIT


def plant_retry(label, original):
    if not memory_bound(label):
        return original
    end = deadline()
    meter = ladder.Meter(original["case_cpu_seconds"])
    meter.limit = ladder.PLANT_CPU
    budget = meter.remaining() - ladder.SAFETY_MARGIN
    if budget < 30:
        return original
    baseline = read(REPORT / f"BASELINE_{label}.json")
    packet, root, answer = map(Path, baseline["paths"])
    proposal = baseline["result"]["proposal"]
    outcome, key = isolated(label, packet, root, proposal["path"] if proposal else None, budget, end)
    meter.charged += outcome["child_cpu_seconds"]
    truth = read(answer)["key"]
    outcome["grade"] = ladder.evaluation(read(packet), truth, key)
    diagnostic = original["oracle"]
    if diagnostic:
        fixed = sorted(int(x) for x, row in (outcome.get("initial_fixed_rows") or {}).items()
                       if row == truth["T"][int(x)])
        untied = diagnostic["planted_rows_fixed_at_root_without_windows"]
        diagnostic["shared_formula_planted_rows_fixed_at_root"] = fixed
        diagnostic["shared_formula_planted_rows_fixed_by_windows"] = sorted(set(fixed) - set(untied))
    total = round(meter.total(), 3)
    overrun = max(0, round(total - ladder.PLANT_CPU, 3))
    if overrun:
        assert outcome["status"] == "CAPPED" and key is None
    return original | dict(original_joint=original["joint"], joint=outcome,
                           shared_joint_cpu_budget=round(budget, 3), case_cpu_seconds=total,
                           case_cpu_overrun_seconds=overrun)


def null_retry(label, original):
    if not memory_bound(label):
        return original
    end = deadline()
    meter = ladder.Meter(original["case_cpu_seconds"])
    meter.limit = ladder.PLANT_CPU
    budget = meter.remaining() - ladder.SAFETY_MARGIN
    if budget < 30:
        return original
    packet = WORK / "packets" / f"{label}.packet.json"
    result, key = isolated(label, packet, packet.with_name(f"{label}.root.json"), None, budget, end)
    meter.charged += result["child_cpu_seconds"]
    total = round(meter.total(), 3)
    assert total < ladder.PLANT_CPU, (label, total)
    return result | dict(original_joint=original, legal_null_key=key is not None, case_cpu_seconds=total)


def recover():
    end = deadline()
    environment((WORK / "tmp").resolve())
    interruptible()
    previous_path = REPORT / "STAGE2.json"
    previous = read(previous_path) if previous_path.exists() else {}
    plan = REPORT / "STAGE2_RECOVERY_START.json"
    if not plan.exists():
        checkpoint("STAGE2_RECOVERY_START", status="RUNNING", end_awake=end,
                   reason="27 surviving branches drove the original formula above the 5 GiB guard. "
                          "Guard-identical constraints now share a disjunction of their repair guards. "
                          "The original controller then hit the native prefix exporter's 4 GiB lifetime "
                          "RSS guard before it could prepare Finnish roots. Each new joint search and "
                          "diagnostic gets an independent RSS history.",
                   case_cpu_ceiling=ladder.PLANT_CPU,
                   failed_finnish_prep_cpu_charge=20,
                   pins={str(p): pin(p) for p in map(Path, (
                       "scripts/jp1746_model.py", "scripts/jp1746_solver.py", "scripts/jl1751_model.py",
                       "scripts/jl1751_solver.py", "scripts/jl1751_joint_worker.py",
                       "scripts/jl1751_exactness.py", "scripts/jl1751_recover.py",
                       "scripts/jl1751_ladder.py", "scripts/jl1751_oracle_worker.py"))})
    if not (REPORT / "COMPACT_EXACTNESS.json").exists():
        check()
    english_worker = WORK / "joint" / "en-600-shared" / "WORKER.json"
    if english_worker.exists() and not (REPORT / "STAGE2_TIMING_CORRECTION.json").exists():
        old_worker = read(english_worker)
        old_summary = read(english_worker.with_name("SUMMARY.json"))
        checkpoint("STAGE2_TIMING_CORRECTION", status="RESERVE_ADDED",
                   problem="English retry's solver timer excluded Python startup and solver release. "
                           "The worker exhausted the allocation without a key, and total CPU exceeded the ceiling.",
                   solver_cpu_seconds=old_summary["cpu_seconds"], child_cpu_seconds=old_worker["cpu_seconds"],
                   added_worker_overhead_reserve_seconds=WORKER_OVERHEAD_RESERVE,
                   updated_controller=pin(Path(__file__)))
    prior_progress = REPORT / "STAGE2_PROGRESS.json"
    initial_cases = previous.get("cases", read(prior_progress)["cases"] if prior_progress.exists() else {})
    progress = REPORT / "STAGE2_RECOVERY_PROGRESS.json"
    cases = read(progress)["cases"] if progress.exists() else {}
    try:
        with patch.multiple(ladder, run_joint=isolated, oracle=isolated_oracle):
            for label in ("en-600", "fi-600"):
                if label in cases:
                    continue
                if label in initial_cases:
                    cases[label] = plant_retry(label, initial_cases[label])
                else:
                    cases[label] = ladder.solve_plant(label, preparation_charge=20 if label == "fi-600" else 0)
                checkpoint("STAGE2_RECOVERY_PROGRESS", status="RUNNING", cases=cases)
            rung = 450 if all(ladder.passes(cases[label]["joint"]) for label in ("en-600", "fi-600")) else 600
            if rung == 450 and "en-450" not in cases:
                cases["en-450"] = initial_cases.get("en-450") or ladder.solve_plant("en-450")
                checkpoint("STAGE2_RECOVERY_PROGRESS", status="RUNNING", cases=cases)
            if previous.get("lowest_rung") == rung and previous.get("matched_near"):
                null = null_retry(f"near-{rung}", previous["matched_near"])
            else:
                null = ladder.solve_null(rung)
    except TimeoutError as exc:
        checkpoint("STAGE2_FINAL", status="AWAKE_CAP", cases=cases, reason=str(exc))
        return
    silent = null["status"] in ("CAPPED", "PROVED_KEYLESS") and not null["legal_null_key"]
    successful = [label for label, result in cases.items() if label.endswith(f"-{rung}")
                  and ladder.passes(result["joint"]) and silent]
    checkpoint("STAGE2_FINAL", status="SUCCESS" if successful else "NO_QUALIFYING_MATCHED_RUNG",
               cases=cases, lowest_rung=rung, matched_near=null, matched_near_silent=silent,
               tested_450=rung == 450, qualifying_at_null_matched_rung=successful)


if __name__ == "__main__":
    recover()
