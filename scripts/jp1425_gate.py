"""Record the queue at JOINT43 checkpoints and recognize fg1412 acceptance."""
import json
import re
import subprocess
import sys
from pathlib import Path

from jp1425_runtime import OUT, ROOT, WORK, begin, checkpoint, event, load, timed

JOBS = Path("/Users/vycdev/eyeloop/longjob")
RUNNER = JOBS.parent / "longjob_runner.sh"
GATE = "gate38_1411"
NEXT_JOB = "freshgate716c_1412_20261118"
RESULT = ROOT / "results/gate38_1411/generated"
JOB_RESULT = ROOT.parent / "NoitaEyePuzzle-longjob-gate38_1411/results/gate38_1411/generated"
GRADE = ROOT / "results/guard38_1404_20261118/JOB_GRADE.json"


def status(boundary):
    status_line = subprocess.check_output([RUNNER, "status"], cwd=ROOT, text=True, timeout=20).strip()
    event("long_job_status", boundary=boundary, status=status_line)
    print(status_line, flush=True)
    return status_line


def acceptance():
    try:
        dispatch = json.loads((JOBS / "current.json").read_text())
    except (FileNotFoundError, json.JSONDecodeError):
        return False
    if dispatch.get("name") != NEXT_JOB:
        return False
    checkpoint("FG_ACCEPTANCE", name=NEXT_JOB, accepted=dispatch.get("accepted"),
               clone=dispatch.get("clone"))
    return True


def handoff(path, block):
    return re.findall(r"\x60\x60\x60sh\n(.*?)\n\x60\x60\x60", path.read_text(), re.S)[block] + "\n"


def shell(tag, source, seconds):
    script = WORK / f"{tag}.sh"
    script.write_text(source)
    try:
        child = timed(tag, ["/bin/sh", script], seconds)
        return child["returncode"] == 0 and child["watchdog"] is None, ""
    except RuntimeError:
        return False, (WORK / "runs" / f"{tag}.log").read_text()[-2200:]


def finish_gate():
    path = ROOT / "results/gate38ready_1411_20261118/HANDOFF.md"
    block = handoff(path, 1)
    ok, err = shell("collect_gate38", block, 420)
    prelude = "\n".join(block.splitlines()[:5]) + "\n"
    if not ok and re.search(r"rejected|non-fast-forward", err, re.I):
        # After a rejected push, retain the committed seal or grade and
        # continue from that point after the handoff's prescribed rebase.
        for index in range(1, 5):
            continuation = "" if GRADE.exists() else block[block.index("git fetch origin main"):]
            retry = prelude + "git pull --rebase origin main\ngit push origin main\n" + continuation
            ok, err = shell(f"collect_gate38_retry{index}", retry, 420)
            if ok or not re.search(r"rejected|non-fast-forward", err, re.I):
                break
    if not ok:
        checkpoint("GATE38", runner_state="finished", action="handoff blocked", error=err)
        return False
    grade = load(GRADE)
    checkpoint("GATE38", runner_state="finished", action="graded",
               selector="frozen R0 plus worst-message guard; no R2 stage",
               verdict=grade["status"], plant_passes=grade["plant_passes"], cases=grade["cases"])
    return True


def archive_failure(state):
    RESULT.mkdir(parents=True, exist_ok=True)
    child = timed("archive_gate38", ["cp", "-cR", f"{JOB_RESULT}/.", f"{RESULT}/"], 300)
    assert child["returncode"] == 0 and child["watchdog"] is None
    tail = subprocess.check_output(["tail", "-n", "40", JOBS / "job.log"],
                                   text=True, timeout=20)
    checkpoint("GATE38", runner_state=state, action="archived without grading",
               job_log_tail=tail.splitlines(), archive=str(RESULT.relative_to(ROOT)))


def submit():
    path = ROOT / "results/freshgate716c_1412_20261118/HANDOFF.md"
    ok, err = shell("submit_fg1412", handoff(path, 0), 240)
    checkpoint("FG_REQUEST", name=NEXT_JOB, status="request written" if ok else "handoff blocked",
               error=err if not ok else None)


def at_boundary(boundary):
    line = status(boundary)
    match = re.search(rf"^long job: {GATE} (finished|failed|expired|stopped)\b", line)
    if match and not (OUT / "GATE38.json").exists():
        begin("STAGE_G")
        state = match[1]
        if state == "finished":
            archived = finish_gate()
        else:
            try:
                archive_failure(state)
                archived = True
            except (RuntimeError, OSError, TimeoutError) as exc:
                checkpoint("GATE38", runner_state=state, action="archive blocked", error=str(exc))
                archived = False
        if archived:
            submit()
        checkpoint("STAGE_G", runner_state=state, collected=archived)
    return line


if __name__ == "__main__":
    at_boundary(sys.argv[1])
    if not acceptance():
        print("fg1412 acceptance absent from runner's current.json", flush=True)
