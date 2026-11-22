"""Run and verify the interrupted pilot with the frozen long-job controller."""
import os
from pathlib import Path
import subprocess
import sys

from ft1578_job import PILOT_INTERRUPT_UNIT
from ft1578_runtime import (OUT, ROOT, RSS_LIMIT, WORK, awake, checkpoint,
                            environment, pin, read, stage_begin, verify, write)

PILOT = WORK / "pilot"


def run():
    deadline = stage_begin(3, 2400)
    freeze = read(OUT / "STAGE2.json")
    assert freeze["status"] == "FROZEN"
    verify(freeze["manifest"])
    argv = [sys.executable, "-B", "scripts/ft1578_job.py", "--pilot"]
    env = os.environ | {"LONGJOB_WORKERS": "2"}
    first = subprocess.run([*argv, "--pilot-interrupt"], env=env, cwd=ROOT)
    result_file = PILOT / "RESULT.json"
    partial = read(result_file)
    assert first.returncode == 130 and partial["stop"] == "pilot_child_interruption", partial
    original = partial["finished"]["29-en-full"]
    snap = ROOT / original["snapshot"]["path"]
    mtime = snap.stat().st_mtime_ns
    assert original["outcome"] == "CERTIFIED"
    assert len(original["certificates"]) == 1 and original["certificates"][0]["correct"] == 1027
    interruption = partial["attempts"][PILOT_INTERRUPT_UNIT][0]
    assert interruption["state"] == "interrupted" and interruption["returncode"] < 0
    assert interruption["reaped"] and interruption["lost_awake_seconds"] >= 15
    before = PILOT / "BEFORE_RESUME.json"
    write(before, partial)

    second = subprocess.run([*argv, "--resume"], env=env, cwd=ROOT)
    result = read(result_file)
    assert second.returncode == 0 and result["status"] == "COMPLETE", result["status"]
    assert awake() < deadline, "Stage 3 awake deadline"
    assert result["peak_workers"] == 2
    rows = result["finished"]
    assert rows["29-en-full"] == original and snap.stat().st_mtime_ns == mtime
    verify(original["snapshot"])
    assert len(result["attempts"]["29-en-full"]) == 1
    assert result["invocations"][1]["skipped_finished"] == sorted(partial["finished"])
    null = rows[PILOT_INTERRUPT_UNIT]
    assert null["outcome"] in ("UNSAT", "TIME_CAP") and not null["certificates"]
    assert null["timing"]["cap_awake_seconds"] == 600 and null["timing"]["reaped"]
    previous, restarted = result["attempts"][PILOT_INTERRUPT_UNIT]
    assert previous == interruption and restarted["restart_of"] == previous["number"]
    assert restarted["previous_lost_awake_seconds"] == previous["lost_awake_seconds"]
    for label in ("57-fi-full", "83-fi-full"):
        row = rows[label]
        assert row["outcome"] == "TIME_CAP" and not row["certificates"]
        assert row["timing"]["cap_awake_seconds"] == 120 and row["load_cnf"]
        assert 0 < row["load_rss_bytes"] < RSS_LIMIT
    for attempts in result["attempts"].values():
        for attempt in attempts:
            assert attempt["reaped"] and 0 < attempt["peak_rss_bytes"] < RSS_LIMIT
            assert attempt["peak_sampled_threads"] == 1, attempt
    checkpoint("STAGE3", status="PASS", units=rows, resume_verified=True,
               original_snapshot_mtime_ns=mtime, result=pin(result_file), before_resume=pin(before),
               interrupted=interruption, restarted=restarted,
               peak_workers=result["peak_workers"], invocations=result["invocations"],
               attempts=result["attempts"], heartbeat_seconds=60)


if __name__ == "__main__":
    environment(WORK / "tmp")
    try:
        run()
    except BaseException as error:
        result = read(PILOT / "RESULT.json")
        checkpoint("STAGE3", status="FAIL", error=repr(error), result=result)
        raise
