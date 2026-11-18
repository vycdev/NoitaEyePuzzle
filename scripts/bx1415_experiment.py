"""Execute the paired BANKEXACT practice runs after their freeze reaches origin."""

from contextlib import ExitStack
from pathlib import Path
import resource
import subprocess
import sys

from bx1415_checks import LOG_ALL, RUNS, bank_file, line, packet_file, singleton_full
from bx1415_run import (
    CLOSEOUT_RESERVE, MIN_CORRECT, MIN_DEPTH_GAIN, RESULTS, ROOT, VARIANT, WORK,
    answer_for, awake, bankread, checkpoint, child_run, configure, deadline, inputs,
    load, out, pin, require, verified,
)

STATS = ("status", "elapsed_seconds", "nodes", "expanded", "frontier_cap", "frontier_peak",
         "beam_pruned", "peak_rss_bytes", "first_certificate_seconds", "root_seconds",
         "root_consistent", "distinct_texts", "certified_completions", "maximum_depth")


def pushed_receipt(path):
    rel = path.relative_to(ROOT).as_posix()
    command = lambda *args: subprocess.check_output(["git", *args], cwd=ROOT, timeout=15)
    commit = command("log", "-1", "--format=%H", "--", rel).decode().strip()
    require(bool(commit) and path.read_bytes() == command("show", f"{commit}:{rel}"),
            "freeze is not committed")
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"],
                   cwd=ROOT, check=True, timeout=15)
    return commit


def confirm_freeze():
    path = RESULTS / "FREEZE.json"
    freeze = load(path)
    require(freeze["status"] == "FROZEN_BEFORE_FULL_SIZE_DECODING", "freeze is incomplete")
    commit = pushed_receipt(path)
    correction_path = RESULTS / "GRADING_RUNTIME_FIX.json"
    sources = {row["path"]: row for row in freeze["sources"]}
    if correction_path.exists():
        pushed_receipt(correction_path)
        correction = load(correction_path)
        for change in correction["source_changes"]:
            original, replacement = change["before"], change["after"]
            require(sources[original["path"]] == original and
                    replacement["path"] == original["path"], "invalid runtime source lineage")
            sources[original["path"]] = replacement
        saved = load(verified(correction["native_seal"]))
        for spec in [saved["reaped"], saved["original_failure"], *saved["files"]]:
            verified(spec)
    for spec in [*sources.values(), freeze["stage0"], freeze["stage1"], freeze["flags"],
                 freeze["decoder"]["binary"], freeze["decoder"]["generated_source"],
                 freeze["grading"]["r2"], freeze["grading"]["guard"]]:
        verified(spec)
    for spec in load(RESULTS / "STAGE0.json")["tables"]:
        verified(spec)
    require(freeze["cases"] == inputs(), "case inputs differ from frozen inputs")
    require(freeze["run_plan"] == {stage: [list(run) for run in jobs] for stage, jobs in RUNS.items()},
            "run plan differs from freeze")
    return commit


def setup(tag, arm, cap, tracked, *, reuse=False):
    label = f"{tag}_{arm}"
    item = inputs()[tag]
    packet = load(verified(item["packet"]))
    domains = [None] * packet["a"]
    bank = None
    if arm == "banked":
        rows = bankread(verified(item["bank"]))
        domains = [None if j in item["flags"] else row for j, row in enumerate(rows)]
        bank = (WORK / f"inputs/{label}.domains" if reuse
                else bank_file(label, domains, packet["n"]))
    truth = None
    if tracked:
        truth = WORK / f"inputs/{tag}_observational.txt"
        if not reuse:
            key = answer_for(tag, packet)["key"]
            truth.write_text("\n".join(map(line, [key["q"], *key["T"]])) + "\n")
    if reuse:
        path = WORK / f"inputs/{label}.txt"
    else:
        require(not out(label).exists(), f"{label}: output already exists")
        path = packet_file(label, packet, cap, bank, track=truth)
    return dict(label=label, tag=tag, arm=arm, cap=cap, packet=packet, domains=domains,
                input=path, bank=bank, truth=truth)


def arm_receipt(job, timing):
    from bx1415_grade import grade

    tag, label, packet = job["tag"], job["label"], job["packet"]
    native = load(out(label))
    require(native["status"] in {"CAPPED", "ALL", "UNSAT", "BEAM_EXHAUSTED"},
            f"{label}: unexpected endpoint {native['status']}")
    receipt = {name: native[name] for name in STATS}
    tracking = None
    if job["truth"]:
        path = out(label, ".truth_progress.json")
        tracking = load(path) if path.exists() else None
        require(tracking is not None or not native["root_consistent"],
                f"{label}: missing planted branch snapshot")
        tracking = tracking or dict(max_depth=-1, max_fixed_key_cells=-1, max_fixed_move_rows=-1,
                                    queue_rank=-1, queue_depth=-1, active_depth=-1)
    answer = answer_for(tag, packet)
    graded = grade(label, packet, answer, job["domains"], job["cap"], native)
    result = dict(case=tag, arm=job["arm"], budget_seconds=job["cap"], timing=timing,
                  native=receipt, nodes_per_second=native["nodes"] / native["elapsed_seconds"],
                  input=pin(job["input"]), bank=pin(job["bank"]) if job["bank"] else None,
                  native_output=pin(out(label)), flags=inputs()[tag]["flags"] if job["bank"] else [],
                  planted_branch=tracking, **graded)
    checkpoint(f"CASE_{label}", **result)
    print(label, "certificates", result["certificates"], "best", result["best_correct"],
          "R2", result["r2"], "guarded", result["r0_guarded"], flush=True)
    return result


def do_wave(stage, jobs, *, tracked=False):
    checkpoint(f"{stage}_START", requested=[list(job) for job in jobs])
    require(awake() + max(job[2] for job in jobs) + 15 + CLOSEOUT_RESERVE < deadline(),
            f"{stage}: remaining awake time cannot fit the budget and closeout")
    prepared = [setup(*job, tracked) for job in jobs]
    require(len(prepared) in (1, 2), "worker limit")
    start = awake()
    before = resource.getrusage(resource.RUSAGE_CHILDREN)
    with ExitStack() as stack:
        waits = [stack.enter_context(child_run(job["label"],
                 [VARIANT, job["input"], out(job["label"]), *LOG_ALL], job["cap"] + 15))
                 for job in prepared]
        timings = [wait() for wait in waits]
    wall = awake() - start
    after = resource.getrusage(resource.RUSAGE_CHILDREN)
    cpu = after.ru_utime + after.ru_stime - before.ru_utime - before.ru_stime
    checkpoint(f"{stage}_REAPED", wall_awake_seconds=wall, own_children_cpu_seconds=cpu,
               mean_active_cpu_cores=cpu / wall, child_timings=timings)
    cases = [arm_receipt(job, timing) for job, timing in zip(prepared, timings, strict=True)]
    return cases, dict(wall_awake_seconds=wall, own_children_cpu_seconds=cpu,
                       mean_active_cpu_cores=cpu / wall)


def pilot(commit):
    reaped_path = RESULTS / "PILOT_REAPED.json"
    if reaped_path.exists():
        require((RESULTS / "GRADING_RUNTIME_FIX.json").exists(), "pilot replay needs the runtime receipt")
        reaped = load(reaped_path)
        cases = [arm_receipt(setup(*job, True, reuse=True), timing)
                 for job, timing in zip(RUNS["PILOT"], reaped["child_timings"], strict=True)]
        power = {name: reaped[name] for name in (
            "wall_awake_seconds", "own_children_cpu_seconds", "mean_active_cpu_cores")}
    else:
        cases, power = do_wave("PILOT", RUNS["PILOT"], tracked=True)
    banked, control = cases
    gain = banked["planted_branch"]["max_depth"] - control["planted_branch"]["max_depth"]
    go = banked["certificates"] > 0 or gain >= MIN_DEPTH_GAIN
    checkpoint("STAGE2", status="GO" if go else "STOP", freeze_commit=commit,
               minimum_extra_depth=MIN_DEPTH_GAIN, planted_depth_gain=gain,
               cases=cases, power_check=power)
    return go


def passes(row):
    return any(result is not None and result["correct"] is not None and
               result["correct"] >= MIN_CORRECT and result["all_differences_equivalent"] and
               result["exact_reencryption"] for result in (row["r2"], row["r0_guarded"]))


def abstains(row):
    return row["r2"] is None and row["r0_guarded"] is None


def time_for(seconds):
    return awake() + seconds + CLOSEOUT_RESERVE < deadline()


def main_panel(commit):
    checkpoint("STAGE3_START", freeze_commit=commit)
    cases = []
    omitted = []
    reserve = 60
    keep_sanity = time_for(2400 * 2 + 900 + 1200 + reserve)
    keep_fi_control = time_for(2400 * 2 + 1200 + reserve)
    if not keep_sanity:
        omitted.append(dict(case="EN_a", arm="banked", reason="awake time limit"))
    if not keep_fi_control:
        omitted.append(dict(case="Q25_FI", arm="unrestricted", reason="awake time limit"))
    for stage in ("QUARTER_EN", "QUARTER_FI", "SANITY", "NULL"):
        if stage == "SANITY" and not keep_sanity:
            continue
        jobs = RUNS[stage]
        if stage == "QUARTER_FI" and not keep_fi_control:
            jobs = jobs[:1]
        if not time_for(max(job[2] for job in jobs) + 30):
            omitted.extend(dict(case=tag, arm=arm, reason="awake time limit") for tag, arm, _ in jobs)
            continue
        outcomes, power = do_wave(stage, jobs)
        checkpoint(stage, status="COMPLETE", cases=outcomes, power_check=power)
        cases.extend(outcomes)
    by_case = {(row["case"], row["arm"]): row for row in cases}
    null = by_case.get(("Q25_null", "banked"))
    null_clean = null is not None and abstains(null) and null["readable_certificates"] == 0
    comparisons = {}
    for tag in ("Q25_EN", "Q25_FI"):
        banked = by_case.get((tag, "banked"))
        control = by_case.get((tag, "unrestricted"))
        comparisons[tag] = None if banked is None or control is None else bool(
            passes(banked) and abstains(control) and null_clean)
    total = sum(result is True for result in comparisons.values())
    checkpoint("STAGE3", status=("PASS" if total else "INCOMPLETE" if omitted else "NO_DEV_PASS"),
               cases=cases, omitted=omitted, quarter_dev_passes=total, comparisons=comparisons,
               null_clean_within_budget=null_clean, gate_handoff_needed=total == 2)


def main():
    configure()
    commit = confirm_freeze()
    singleton_path = RESULTS / "SINGLETON.json"
    if not singleton_path.exists():
        singleton_full()
    require(load(singleton_path)["status"] == "PASS", "singleton checks must pass first")
    pilot_path = RESULTS / "STAGE2.json"
    go = load(pilot_path)["status"] == "GO" if pilot_path.exists() else pilot(commit)
    if go:
        if not (RESULTS / "STAGE3.json").exists():
            main_panel(commit)
    elif not (RESULTS / "STAGE3.json").exists():
        checkpoint("STAGE3", status="STOPPED_BY_PILOT_RULE", cases=[], freeze_commit=commit,
                   gate_handoff_needed=False, null_clean_within_budget=None)


if __name__ == "__main__":
    try:
        main()
    except Exception as error:
        checkpoint("RUN_FAILURE", status="FAIL", reason=str(error))
        raise
