"""Recover supervision and reporting for the frozen puzzle ladder."""
import os
from pathlib import Path
import sys
from types import FunctionType

import cg1426_run as run
from sc1409_replay_io import pin, read

ORIGINAL_FI0 = "main_cr_fi0_cr_fi0"


class ChildSignals:
    """Use the individual, single-worker child PID for watchdog signals."""

    def __getattr__(self, name):
        return getattr(os, name)

    @staticmethod
    def killpg(pid, sig):
        os.kill(pid, sig)


def install_watchdog():
    original = run.supervisor.children
    environment = original.__globals__ | {"os": ChildSignals()}
    run.children = FunctionType(original.__code__, environment, original.__name__)


def summary(path, raw):
    grade = raw["grading"]
    return dict(case=raw["case"], arm=raw["arm"], receipt=pin(path), peak_bytes=raw["peak_bytes"],
                stop=raw["status"], pool=grade["certificates"],
                first=(grade["first"] or {}).get("correct"), best=grade["best_correct"],
                best_r2_rank=grade["best_r2_rank"],
                decisions={rule: grade[rule] for rule in run.RULES}, meets_98=grade["meets_98"])


def resume_comparison():
    initial_error = read(run.OUT / "STAGE3_ERROR.json")
    run.need("PermissionError" in initial_error["error"], "expected the stage 3 signal failure")
    run.begin("3_RESUME")
    protocol = run.frozen()
    spec = protocol["cases"]["cr_fi0"]
    tag = f"{ORIGINAL_FI0}_G"
    timing_path = run.output_path(tag).with_suffix(".timing.json")
    timing = read(timing_path)
    seconds = protocol["comparison"]["seconds"]
    run.need(timing["reaped"] and timing["returncode"] == 0 and timing["cap_seconds"] == seconds,
             "original G receipt incomplete")
    graded_run = run.previous_stage.profile_result(timing)
    abandoned_tag = f"{ORIGINAL_FI0}_P"
    abandoned = run.output_path(abandoned_tag)
    run.need(not abandoned.with_suffix(".timing.json").exists(), "original P was reaped")
    run.checkpoint("ORIGINAL_FI0_SEALED", status="G_REAPED_P_TIMING_INCOMPLETE",
                   G={k: graded_run[k] for k in ("status", "timing", "output")},
                   P={key: pin(p) for key, p in
                      (("last", abandoned), ("watchdog", abandoned.with_suffix(".watchdog.json")),
                       ("log", abandoned.with_suffix(".log")))},
                   error=pin(run.OUT / "STAGE3_ERROR.json"),
                   treatment="Preserve the interrupted P output without scoring it. Retry only P at the frozen cap.")
    grading = run.score_pool("cr_fi0", spec, graded_run, protocol["scoring"])
    g_receipt = run.OUT / f"{tag.upper()}.json"
    raw = run.checkpoint(tag.upper(), **graded_run, case="cr_fi0", arm="G", grading=grading,
                         peak_bytes=max(timing["peak_rss_bytes"], timing["sampled_rss_bytes"]))
    rows = []
    for arm in run.ARMS:
        path = run.OUT / f"MAIN_EN_A_EN_A_{arm}.json"
        rows.append(summary(path, read(path)))
    rows.extend(run.batch("replay_main", [("cr_fi0", "P", seconds)], protocol))
    rows.append(summary(g_receipt, raw))
    counts = {arm: {rule: sum(row["meets_98"][rule] for row in rows if row["arm"] == arm)
                    for rule in run.RULES} for arm in run.ARMS}
    winner = max(run.ARMS, key=lambda arm: counts[arm]["C1"])
    run.checkpoint("STAGE3", status="COMPLETE_AFTER_WATCHDOG_RECOVERY",
                   counts=counts, better_arm=winner, cases=rows,
                   recovery=pin(run.OUT / "ORIGINAL_FI0_SEALED.json"))


def close_quarter():
    run.begin("5_CLOSE")
    protocol = run.frozen()
    cfg = protocol["quarter"]
    case = cfg["case"]
    arm = read(run.OUT / "STAGE4.json")["better_arm"]
    tag = f"quarter_{case}_{arm}"
    error_path = run.OUT / "STAGE5_RESUME_ERROR.json"
    run.need("BrokenPipeError" in read(error_path)["error"], "expected the reporting interruption")
    sealed = run.OUT / "QUARTER_SEALED.json"
    seal = read(sealed)
    timing = read(run.output_path(tag).with_suffix(".timing.json"))
    run.need(timing["reaped"] and timing["cap_seconds"] == cfg["seconds"]
             and timing["returncode"] == 0, "quarter child receipt incomplete")
    graded_run = run.previous_stage.profile_result(timing)
    run.need(seal["status"] == "SEALED_SYNTHETIC_OUTPUTS"
             and seal["rows"] == {tag: {k: graded_run[k] for k in ("status", "timing", "output")}},
             "quarter outcome differs from its saved seal")
    grading = run.score_pool(case, protocol["cases"][case], graded_run, protocol["scoring"])
    path = run.OUT / f"{tag.upper()}.json"
    raw = run.checkpoint(tag.upper(), **graded_run, case=case, arm=arm, grading=grading,
                         peak_bytes=max(timing["peak_rss_bytes"], timing["sampled_rss_bytes"]))
    run.checkpoint("STAGE5", status="COMPLETE", cases=[summary(path, raw)], seal=pin(sealed),
                   reporting_interruption=pin(error_path))


if __name__ == "__main__":
    run.configure()
    install_watchdog()
    stage = sys.argv[1]
    try:
        {"3": resume_comparison, "4": run.stage4, "5": run.stage5,
         "5-close": close_quarter}[stage]()
    except Exception as error:
        run.checkpoint(f"STAGE{stage}_RESUME_ERROR", status="ERROR", error=repr(error))
        raise
