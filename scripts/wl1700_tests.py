"""Verify the queue wrapper on one worker before publishing a long-job request."""

import argparse
import os
from pathlib import Path
import signal
import subprocess
import sys
import time

from ft1578_runtime import ROOT, awake, environment, pin, read, write
from wl1700_job import (FINNISH, FREEZE, NULL, REGRESSION, round_digest, run_job,
                        schedule, settings, stage_name)
from wl1700_prepare import RECEIPTS, WORK, checkpoint

TEST = WORK / "tests"
REGRESSION_CAP = 900
SMOKE_CAP = 600
RESUME_FIRST = 300
RESUME_AFTER = 150
SHUFFLE_CAP = 180


def freeze():
    inputs = read(RECEIPTS / "STAGE0.json")
    assert inputs["status"] == "PASS"
    fields = ("assets", "sources", "native_sat", "archive_commit",
              "archive_receipts", "initial_cnf", "archived_ranked", "runtime")
    write(FREEZE, {field: inputs[field] for field in fields} | {
        "settings": settings(),
        "code": [pin(ROOT / f"scripts/wl1700_{role}.py")
                 for role in ("prepare", "job", "tests")],
        "tests": {"regression_awake_seconds": REGRESSION_CAP,
                  "smoke_awake_seconds": SMOKE_CAP, "resume_first_awake_seconds": RESUME_FIRST,
                  "resume_after_awake_seconds": RESUME_AFTER, "shuffle_awake_seconds": SHUFFLE_CAP},
        "english_soft_table": "Build once with the archived smoother and reuse on restart.",
        "acceptance": "Seal before reading the planted key, then replay all nine messages and grade.",
        "resume": "Restore completed rounds, active cutoffs and pins, cumulative time and transport refinements. Native learned clauses survive limited calls within a solver process.",
        "caps": "Record caps as unresolved. Shuffle UNSAT requires a base contradiction or empty assumption core.",
    })
    checkpoint("STAGE1", status="PASS", freeze=pin(FREEZE), settings=settings())


def run_one(test, label, *, cap, wall, resume=False, interval=10, mode="ranked", slot="A"):
    return run_job(TEST / test, {slot: [label]}, {label: cap}, wall,
                   resume=resume, interval=interval, mode=mode)


def timings(test):
    return [read(path) for path in sorted((TEST / test).glob("*.timing.json"))]


def compact(result, label):
    row = result["cases"][label]
    return {key: row.get(key) for key in (
        "status", "slot", "elapsed_awake_seconds", "cpu_seconds", "ranked_prefix_hits",
        "exact_messages", "letters_replayed", "names_matched", "names_total",
        "moves_matched", "moves_total", "used_moves_matched", "unused_move_rows",
        "completed_rounds", "active_round", "cutoffs", "pins", "dropped_pins",
        "transport_batches", "current_cnf")}


def regression():
    start = checkpoint("STAGE2A_START", status="RUNNING", cap=REGRESSION_CAP)
    began = awake()
    result = run_one("regression", REGRESSION, cap=REGRESSION_CAP, wall=REGRESSION_CAP)
    elapsed = awake() - began
    row = compact(result, REGRESSION)
    assert row["status"] == "CERTIFIED" and row["exact_messages"] == 9 and elapsed <= REGRESSION_CAP
    assert row["ranked_prefix_hits"] == 985 and row["names_matched"] == 43
    assert row["moves_matched"] == 26 and len(row["completed_rounds"]) == 1
    directory = TEST / "regression"
    seal = pin(stage_name(directory, REGRESSION))
    first = timings("regression")
    again = run_one("regression", REGRESSION, cap=REGRESSION_CAP,
                    wall=REGRESSION_CAP, resume=True)
    assert seal == pin(stage_name(directory, REGRESSION)) and timings("regression") == first
    assert compact(again, REGRESSION) == row
    checkpoint("STAGE2A", status="PASS", began_utc=start["utc"], case=row,
               end_to_end_awake_seconds=elapsed, child=first, finished_case_skipped_on_resume=True)


def smoke():
    start = checkpoint("STAGE2B_START", status="RUNNING", cap=SMOKE_CAP)
    result = run_one("smoke", FINNISH, cap=SMOKE_CAP, wall=SMOKE_CAP, mode="smoke")
    row = compact(result, FINNISH)
    saved = read(stage_name(TEST / "smoke", FINNISH))
    assert row["status"] == "CERTIFIED" and row["exact_messages"] == 9
    assert saved["smoke_name_literals"] == 0 and saved["smoke_move_literals"] > 0
    assert row["moves_matched"] == 27
    # Exercise transport restoration on a separate checkpoint copy. An
    # interrupted append must be discarded before the frozen model is rebuilt.
    source = stage_name(TEST / "smoke", FINNISH)
    replay = stage_name(TEST / "transport-replay", FINNISH)
    replay.parent.mkdir(parents=True)
    saved.pop("certificate")
    committed = source.with_name("transport.jsonl").read_bytes()
    assert len(committed) == saved["transport_bytes"] and saved["transport_batches"] > 0
    journal = replay.with_name("transport.jsonl")
    journal.write_bytes(committed + b'{"interrupted":')
    write(replay, saved | {"status": "SEARCHING"})
    restored = run_one("transport-replay", FINNISH, cap=SMOKE_CAP, wall=SMOKE_CAP,
                       resume=True, mode="smoke")
    restored_saved = read(replay)
    assert restored["cases"][FINNISH]["status"] == "CERTIFIED"
    assert restored_saved["resume_events"][-1]["transport_batches"] == saved["transport_batches"]
    assert journal.read_bytes().startswith(committed) and b'{"interrupted":' not in journal.read_bytes()
    checkpoint("STAGE2B", status="PASS", began_utc=start["utc"], case=row,
               child=timings("smoke") + timings("transport-replay"),
               move_assumptions=saved["smoke_move_literals"], name_assumptions=0,
               ranked_guards_assumed=0, restored_transport_batches=saved["transport_batches"],
               discarded_interrupted_append=True)


def start_resume_controller(resume):
    command = [sys.executable, "-B", str(Path(__file__).resolve()), "resume-child"]
    if resume:
        command.append("--resume")
    with (TEST / f"resume-controller-{int(resume)}.log").open("w") as log:
        return subprocess.Popen(command, cwd=ROOT, start_new_session=True, stdout=log,
                                stderr=subprocess.STDOUT)


def resume():
    start = checkpoint("STAGE2C_START", status="RUNNING", first_window=RESUME_FIRST)
    directory = TEST / "resume"
    path = stage_name(directory, FINNISH)
    progress_path = directory / "PROGRESS.json"
    first_started = awake()
    first = start_resume_controller(False)
    try:
        while awake() - first_started < RESUME_FIRST:
            if first.poll() is not None:
                raise RuntimeError("First Finnish controller exited before the interruption")
            time.sleep(2)
        # Take the durable snapshot after stopping the owned worker.
        pid = read(progress_path)["running_pids"]["A"]
        assert os.getpgid(pid) == first.pid
        os.kill(pid, signal.SIGKILL)
        assert first.wait(timeout=30) != 0
        durable = read(path)
        assert durable["status"] == "SEARCHING" and durable["completed_rounds"]
        assert durable["ranked_prefix_hits"] == 488
        assert durable["active_round"]["number"] == len(durable["completed_rounds"]) + 1
        write(TEST / "resume-durable-before.json", durable)
    finally:
        if first.poll() is None:
            first.terminate()
            first.wait(timeout=30)

    second = start_resume_controller(True)
    try:
        before = durable["active_round"]
        restarted_at = awake()
        while awake() - restarted_at < RESUME_AFTER:
            if second.poll() is not None:
                raise RuntimeError("Restarted Finnish controller exited before the replay check")
            after = read(path)
            progress = read(progress_path)["cases"][FINNISH]
            event = after["resume_events"][-1] if after["resume_events"] else {}
            live = after["active_round"]
            if (event.get("entered_round") == before["number"] and live
                    and progress.get("utc") == after["utc"] and
                    (live["number"], live["calls"]) > (before["number"], before["calls"])):
                break
            time.sleep(2)
        else:
            raise TimeoutError("No post-resume progress from the checkpointed Finnish round")
        count = len(durable["completed_rounds"])
        assert event["previous_awake_seconds"] == durable["elapsed_awake_seconds"]
        assert event["completed_rounds"] == count
        assert event["completed_rounds_sha256"] == event["restored_rounds_sha256"]
        assert event["restored_rounds_sha256"] == round_digest(after["completed_rounds"][:count])
        assert after["completed_rounds"][:count] == durable["completed_rounds"]
        assert durable["cutoffs"] == event["cutoffs"] == event["restored_cutoffs"]
        assert durable["pins"] == event["pins"] == event["restored_pins"]
        assert durable["active_round"] == event["active_round"]
        assert event["transport_batches"] == event["restored_transport_batches"]
        assert progress["cutoffs"] == after["cutoffs"]
        assert after["elapsed_awake_seconds"] > durable["elapsed_awake_seconds"]
        assert read(progress_path)["running_pids"]["A"] != pid
        write(TEST / "resume-durable-after.json", after)
    finally:
        if second.poll() is None:
            second.terminate()
            second.wait(timeout=30)
    checkpoint("STAGE2C", status="PASS", began_utc=start["utc"], child=timings("resume"),
               before=dict(utc=durable["utc"], elapsed_awake_seconds=durable["elapsed_awake_seconds"],
                           completed_rounds=durable["completed_rounds"], cutoffs=durable["cutoffs"],
                           pins=durable["pins"], active_round=before,
                           transport_batches=durable["transport_batches"]),
               after=dict(utc=after["utc"], elapsed_awake_seconds=after["elapsed_awake_seconds"],
                          completed_rounds=after["completed_rounds"], cutoffs=after["cutoffs"],
                          pins=after["pins"], active_round=live,
                          transport_batches=after["transport_batches"]),
               restore=event, progress_matches_checkpoint=True,
               first_worker_killed=True, prior_completed_rounds_identical=True)


def shuffle():
    start = checkpoint("STAGE2D_START", status="RUNNING", cap=SHUFFLE_CAP)
    label = schedule(2)["B"][0]
    assert label == NULL and schedule(1)["A"][1] == NULL
    result = run_one("shuffle", label, cap=SHUFFLE_CAP, wall=SHUFFLE_CAP, slot="B")
    row = compact(result, label)
    assert row["slot"] == "B" and row["ranked_prefix_hits"] == 243
    assert row["active_round"] or row["completed_rounds"] or row["status"] in {"CERTIFIED", "UNSAT"}
    checkpoint("STAGE2D", status="PASS", began_utc=start["utc"], case=row,
               child=timings("shuffle"), full_schedule=schedule(2), serial_schedule=schedule(1))


def stop(signum, _frame):
    raise InterruptedError(f"Resume controller received signal {signum}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("test", choices=("freeze", "regression", "smoke", "resume", "shuffle",
                                         "resume-child"))
    parser.add_argument("--resume", action="store_true")
    args = parser.parse_args()
    environment(WORK / "tmp")
    TEST.mkdir(parents=True, exist_ok=True)
    if args.test == "resume-child":
        signal.signal(signal.SIGTERM, stop)
        run_one("resume", FINNISH, cap=900, wall=900, resume=args.resume)
    else:
        {"freeze": freeze, "regression": regression, "smoke": smoke,
         "resume": resume, "shuffle": shuffle}[args.test]()


if __name__ == "__main__":
    main()
