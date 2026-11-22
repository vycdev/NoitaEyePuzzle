"""Submit the verified synthetic puzzle job and wait briefly for acceptance."""
import argparse
from datetime import datetime, timezone
from pathlib import Path
import subprocess
import sys
import time

from ft1578_runtime import (NAME, OUT, ROOT, WORK, awake, checkpoint, environment, free_disk,
                            read, stage_begin, verify, write)

REQUEST = ROOT / "results/longjob/generated/REQUEST.json"
CURRENT = Path.home() / "eyeloop/longjob/current.json"


def git(*args):
    subprocess.run(["git", *args], cwd=ROOT, check=True, stdout=subprocess.DEVNULL)


def submit():
    started = read(OUT / "STAGE4_START.json")
    deadline = min(awake() + 900, started["deadline_awake"] - 45)
    assert deadline > awake()
    assert read(OUT / "STAGE0.json")["status"] == "PASS"
    copy = read(OUT / "COPY.json")
    assert copy["status"] == "VERIFIED"
    for spec in copy["files"]:
        verify(spec)
    assert read(OUT / "STAGE3.json")["status"] == "PASS"
    verify(read(OUT / "STAGE2.json")["manifest"])
    for spec in read(OUT / "INPUTS.json")["job_freeze"]:
        verify(spec)
    git("merge-base", "--is-ancestor", "HEAD", "origin/main")
    required = ["PLAN.md", "INPUTS.json", "COPY.json", *[f"STAGE{i}.json" for i in range(4)]]
    paths = [str((OUT / part).relative_to(ROOT)) for part in required]
    paths.extend(["scripts/ft1578_job.py", "scripts/ft1578_worker.py", "scripts/ft1578_runtime.py"])
    git("ls-files", "--error-unmatch", "--", *paths)
    git("diff", "--exit-code", "HEAD", "--", *paths)
    if REQUEST.exists():
        raise FileExistsError("Another long-job request already exists in this clone")
    request = dict(name=NAME, step=1578, workers=2, max_hours=48,
                   command=[str(Path.home() / "eyeloop/venv/bin/python"), "-B", "scripts/ft1578_job.py", "--resume"],
                   purpose=("Give the frozen whole-text solver hours on 43-, 57- and 83-card Eye-geometry "
                            "practice messages: certificates mean an Eye-sized whole-text key is reachable "
                            "by time; caps at 57 mean a new engine is needed."))
    free_disk()
    REQUEST.parent.mkdir(parents=True, exist_ok=True)
    write(REQUEST, request)
    checkpoint("REQUEST", status="SUBMITTED", request=request)
    current = {}
    while awake() < deadline:
        try:
            current = read(CURRENT) or {}
        except json.JSONDecodeError:
            current = {}
        if all(current.get(k) == v for k, v in request.items()) and current.get("clone") and current.get("source") == str(ROOT):
            utc = datetime.fromtimestamp(current["accepted"], timezone.utc).isoformat()
            copy_root = Path(current["clone"])
            packets = read(OUT / "INPUTS.json")["units"]
            present = all((copy_root / spec[key]["path"]).is_file() for spec in packets.values()
                          for key in ("packet", "root"))
            checkpoint("STAGE4", status="ACCEPTED", accepted_utc=utc, runner=current,
                       staged_inputs_present_in_copy=present)
            return
        time.sleep(min(10, max(0, deadline-awake())))
    checkpoint("STAGE4", status="ACCEPTANCE_UNCONFIRMED", last_runner_name=current.get("name"),
               request_still_waiting=REQUEST.exists())


if __name__ == "__main__":
    import json
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--begin", action="store_true")
    args = parser.parse_args()
    environment(WORK / "tmp")
    if args.begin:
        stage_begin(4, 1200)
    else:
        submit()
