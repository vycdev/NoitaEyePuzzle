"""Publish the precommitted Long31 launcher request and check acceptance."""
from datetime import datetime, timezone
import json
import os
from pathlib import Path
import subprocess
import sys
import time

from lj1532_runtime import BULK, OUT, PYTHON, START, WORK, awake, checkpoint, handle_signals, utc, write
from sc1409_replay_io import pin, read

QUEUE = Path("results/longjob/generated/REQUEST.json")
LAUNCHER = Path("/Users/vycdev/eyeloop/longjob")


def launcher_snapshot():
    try:
        current = read(LAUNCHER / "current.json")
    except (FileNotFoundError, json.JSONDecodeError):
        current = {}
    try:
        state = (LAUNCHER / "state").read_text().strip()
    except FileNotFoundError:
        state = None
    return current, state


def submit(commit):
    plan_path = OUT / "PLAN.json"
    plan = read(plan_path)
    test = read(OUT / "STAGE1.json")
    assert test["status"] == "PASS" and test["plan"] == pin(plan_path)
    subprocess.run(["git", "merge-base", "--is-ancestor", commit, "origin/main"], check=True, timeout=15)
    for path in [plan_path, *sorted(Path("scripts").glob("lj1532_*.py"))]:
        assert subprocess.check_output(["git", "show", f"{commit}:{path}"], timeout=15) == path.read_bytes()
    stage = read(OUT / "STAGE2_START.json")
    deadline = read(START)["awake_origin"] + min(stage["awake_seconds"] + 1200, 9000 - 60)
    assert awake() < deadline
    check_stop = handle_signals()
    request = dict(name=plan["name"], step=plan["step"], max_hours=plan["max_hours"],
                   workers=plan["workers"], command=[PYTHON, "-B", "scripts/lj1532_job.py", "--resume"],
                   purpose="Give the frozen E+P solver hours on the unresolved 29–31-card practice texts and their shuffle to measure certificate latency and grade 31-card recovery.")
    current, state = launcher_snapshot()
    before = dict(current=current.get("name"), state=state)
    publication = WORK / "request.json"
    write(publication, request)
    QUEUE.parent.mkdir(parents=True, exist_ok=True)
    try:
        # The hard link publishes a complete JSON file and never replaces a request.
        os.link(publication, QUEUE)
    except FileExistsError:
        checkpoint("STAGE2", status="NOT_SUBMITTED", reason="A pending request already occupies this lane's queue file.",
                   request=request, commit=commit, launcher_before=before)
        return
    submitted = utc()
    start = awake()
    accepted_at = None
    record = dict(commit=commit, request=request, submitted_utc=submitted, publication=pin(publication),
                  queue=str(QUEUE), launcher_before=before)

    def save(status, current, state, progress=None):
        details = dict(record, status=status, launcher_state=state, launcher_current=current,
                       waited_seconds=awake() - start, startup_progress=progress)
        if current.get("name") == request["name"]:
            details["accepted_utc"] = datetime.fromtimestamp(current["accepted"], timezone.utc).isoformat()
        checkpoint("STAGE2", **details)

    save("SUBMITTED", current, state)
    while True:
        check_stop()
        current, state = launcher_snapshot()
        if current.get("name") == request["name"]:
            assert all(current[key] == request[key] for key in ("name", "step", "max_hours", "workers", "command"))
            assert Path(current["source"]) == Path.cwd()
            if accepted_at is None:
                accepted_at = awake()
                save("ACCEPTED", current, state)
            startup = None
            if "clone" in current:
                path = Path(current["clone"]) / BULK / "PROGRESS.json"
                if path.exists():
                    progress = read(path)
                    startup = {key: progress[key] for key in ("utc", "status", "workers", "finished", "active", "pending")}
            started = startup and (len(startup["active"]) == request["workers"] or startup["finished"])
            if started or state in {"failed", "expired", "finished"} or awake() - accepted_at >= 40:
                save("ACCEPTED", current, state, startup)
                return
        remaining = min(start + 900, deadline) - awake()
        if remaining <= 0:
            save("ACCEPTED" if accepted_at is not None else "NOT_ACCEPTED_IN_WINDOW", current, state)
            return
        time.sleep(min(remaining, 5 if accepted_at is not None else 15))


if __name__ == "__main__":
    submit(sys.argv[1])
