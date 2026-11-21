"""Request the rehearsed Noita gate and record the runner's acceptance."""
from datetime import datetime, timezone
import json
from pathlib import Path
import subprocess
import time

from cg1551_job import PLAN
from cg1551_pins import revision_bytes
from cg1551_prepare import COHORT
from cg1551_runtime import OUT, PYTHON, ROOT, awake, local_pin, remaining, setup, stage, verify_local, write
from sc1409_replay_io import read

NAME = "coregate360_1551_20261121"
REQUEST = ROOT / "results/longjob/generated/REQUEST.json"
RUNNER = Path.home() / "eyeloop/longjob"


def request():
    stage("STAGE4_START", status="RUNNING")
    assert remaining() > 1200
    rehearsal = OUT / "STAGE3.json"
    for path in (rehearsal, COHORT, PLAN):
        assert path.read_bytes() == revision_bytes("origin/main", path)
    tested = read(rehearsal)
    assert tested["status"] == "PASS" and tested["planted_correct"] >= 1007
    verify_local(tested["retained"])
    revision = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=ROOT, text=True).strip()
    receipt = OUT / "REQUEST_SUBMITTED.json"
    if not receipt.exists():
        assert not REQUEST.exists(), "An earlier request is still queued in this clone"
        packet = dict(name=NAME, step=1551, command=[str(PYTHON), "-B", "scripts/cg1551_job.py", "--resume"],
                      workers=2, max_hours=12,
                      purpose="Test whether branch-robust copy ties recover fresh bilingual Noita practice "
                              "puzzles with 360 supplied letters while matched suffix shuffles stay silent.")
        REQUEST.parent.mkdir(parents=True, exist_ok=True)
        write(REQUEST, packet)
        stage("REQUEST_SUBMITTED", status="QUEUED", requested_revision=revision, request=packet)
    cutoff = awake() + 900
    while awake() < cutoff:
        try:
            current = read(RUNNER / "current.json")
        except (FileNotFoundError, json.JSONDecodeError):
            current = {}
        if current.get("name") == NAME and current.get("clone"):
            assert current["step"] == 1551 and current["workers"] == 2 and current["max_hours"] == 12
            assert Path(current["source"]) == ROOT
            commit_path = RUNNER / "commit"
            if commit_path.exists() and commit_path.read_text().strip() == revision:
                accepted = datetime.fromtimestamp(current["accepted"], tz=timezone.utc).isoformat()
                stage("STAGE4", status="ACCEPTED", accepted_utc=accepted,
                      requested_revision=revision, accepted_revision=revision,
                      workers=current["workers"], max_hours=current["max_hours"],
                      source=local_pin(receipt), job_name=NAME)
                return
        time.sleep(min(20, max(0, cutoff - awake())))
    stage("STAGE4", status="ACCEPTANCE_UNCONFIRMED", waited_awake_seconds=900,
          requested_revision=revision, source=local_pin(receipt), job_name=NAME)


if __name__ == "__main__":
    setup()
    request()
