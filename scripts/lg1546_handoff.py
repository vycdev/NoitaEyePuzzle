"""Verify and submit the already sealed GATE391 request after LONG31 publication."""
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import time
from datetime import datetime, UTC

from lg1546_grade import COPY, JOB_STATE, LIMIT, OUT, ROOT, WORK, awake, checkpoint, origin, start, verify
from sc1409_replay_io import pin, read

GATE = "gate391_1542_20261121"
GATE_OUT = Path("results") / GATE
GATE_WORK = Path("generated/gt1542")
GATE_COMMIT = "ec015a60d"
REQUEST = ROOT / "results/longjob/generated/REQUEST.json"


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, timeout=30).strip()


def verify_gate():
    for name in ("PLAN.md", "PANEL.json", "BULK_MANIFEST.json", "REQUEST.ready.json", "STAGE1.json", "STAGE4.json"):
        rel = GATE_OUT / name
        assert (ROOT / rel).read_bytes().rstrip() == git("show", f"{GATE_COMMIT}:{rel}"), rel
    directory = ROOT / GATE_OUT
    manifest = read(directory / "BULK_MANIFEST.json")
    seals = read(directory / "PANEL.json")["sealed_answers"]
    listed_seals = {}
    for entry in manifest["files"]:
        relative = Path(entry["path"])
        path = ROOT / relative
        if relative.is_relative_to(GATE_WORK / "sealed"):
            assert stat.S_IMODE(path.stat().st_mode) == 0o600
            listed_seals[relative.stem] = entry
        # For the envelopes, verify the commitment as opaque bytes without decoding them.
        verify(entry, path)
    assert len(seals) == 4 and seals == listed_seals
    assert stat.S_IMODE((ROOT / GATE_WORK / "sealed").stat().st_mode) == 0o700
    assert read(directory / "STAGE1.json")["unopened_seals"]
    for name in ("OUTPUT_SEAL.json", "RESULT.json", "GRADER_RUN.json"):
        assert not (directory / "generated" / name).exists()
    ready = directory / "REQUEST.ready.json"
    verify(read(directory / "STAGE4.json")["request"], ready)
    request = read(ready)
    assert request["name"] == GATE and request["max_hours"] == 4 and request["workers"] == 2
    return request, len(manifest["files"])


def install(grade_commit, stage):
    assert read(OUT / "STAGE3.json")["status"] == "GRADED"
    git("merge-base", "--is-ancestor", GATE_COMMIT, "HEAD")
    git("merge-base", "--is-ancestor", grade_commit, "HEAD")
    git("merge-base", "--is-ancestor", grade_commit, "origin/main")
    assert git("show", f"{grade_commit}:{OUT.relative_to(ROOT)}/STAGE3.json") == (OUT / "STAGE3.json").read_bytes().rstrip()
    manifest = read(OUT / "BULK_MANIFEST.json")
    for entry in manifest["files"]:
        verify(entry, COPY / entry["path"])
    request, files_checked = verify_gate()
    plan = (ROOT / GATE_OUT / "PLAN.md").read_text()
    # This pinned plan fixes per-cell limits and omits a launcher-hour limit.
    assert "4,200 awake-second cap" in plan and "1,500 awake seconds" in plan
    assert "max_hours" not in plan and "four-hour" not in plan and "4-hour" not in plan
    request["max_hours"] = 8
    assert awake() < origin() + LIMIT - 1500
    assert not REQUEST.exists(), "The local launcher queue already has a request"
    current = read(JOB_STATE / "current.json")
    assert current["name"] != GATE, "Gate request has already been accepted"
    temporary = WORK / "gate_request.json"
    with temporary.open("w") as stream:
        json.dump(request, stream, indent=2)
        stream.write("\n")
        stream.flush()
        os.fsync(stream.fileno())
    request_pin = {**pin(temporary), "path": str(REQUEST.relative_to(ROOT))}
    try:
        os.link(temporary, REQUEST)
    finally:
        temporary.unlink()
    return checkpoint("GATE_REQUEST", status="INSTALLED", grade_commit=grade_commit,
                      previous_job=current["name"], gate_commit=GATE_COMMIT, plan_max_hours_frozen=False,
                      ready_max_hours=4, installed_max_hours=8, gate_manifest_files_checked=files_checked,
                      retained_job_files_checked=len(manifest["files"]), fresh_seals_decoded=0,
                      request=request, request_pin=request_pin, stage_started=stage["utc"],
                      reason="Allow for launcher and busy-Mac delays while retaining the frozen per-root and shuffle caps.")


def await_acceptance(installed):
    cutoff = min(origin() + installed["awake_seconds"] + 1500, origin() + LIMIT - 120)
    while True:
        try:
            current = read(JOB_STATE / "current.json")
        except (FileNotFoundError, ValueError):
            current = {}
        if current.get("name") == GATE and "clone" in current:
            assert current["source"] == str(ROOT) and current["max_hours"] == 8
            accepted = datetime.fromtimestamp(current["accepted"], UTC).isoformat()
            checkpoint("STAGE4", status="ACCEPTED", accepted_utc=accepted,
                       launcher_state=(JOB_STATE / "state").read_text().strip(), launcher=current,
                       grade_commit=installed["grade_commit"], max_hours=8)
            return
        left = cutoff - awake()
        if left <= 0:
            checkpoint("STAGE4", status="ACCEPTANCE_UNCONFIRMED", request_installed=True,
                       max_hours=8, launcher=current, grade_commit=installed["grade_commit"])
            return
        time.sleep(min(20, left))


if __name__ == "__main__":
    commit, = sys.argv[1:]
    try:
        started = start(4, 1500)
        installed = install(commit, started)
        await_acceptance(installed)
    except Exception as error:
        checkpoint("STAGE4", status="ERROR", detail=repr(error),
                   request_installed=(OUT / "GATE_REQUEST.json").is_file())
        raise
