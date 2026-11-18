"""Check the long-job runner and invoke the two published handoff blocks."""
from pathlib import Path
import re
import subprocess

from cq1429_runtime import GIB, OUT, WORK, checkpoint, children, deadline, awake, need
from sc1409_replay_io import pin, read

RUNNER = Path.home() / "eyeloop/longjob_runner.sh"
STATE = Path.home() / "eyeloop/longjob"
GATE = Path("results/gate38ready_1411_20261118/HANDOFF.md")
FRESH = Path("results/freshgate716c_1412_20261118/HANDOFF.md")
GUARD = Path("results/guard38_1404_20261118")
OUTPUT = Path("results/gate38_1411/generated")
INTAKE = Path("/Users/vycdev/code/NoitaEyePuzzle-fg1412-intake")
NEXT_JOB = "freshgate716c_1412_20261118"
JOB = "gate38_1411"


def status():
    return subprocess.run([RUNNER, "status"], capture_output=True, text=True,
                          check=True, timeout=15).stdout.strip()


def pending_request():
    request = INTAKE / "results/longjob/generated/REQUEST.json"
    current = STATE / "current.json"
    if current.exists():
        accepted = read(current)
        if accepted.get("name") == NEXT_JOB and accepted.get("step") == 1412:
            return dict(state="accepted", current=dict(
                name=accepted["name"], step=accepted["step"], accepted=accepted["accepted"],
                source=accepted.get("source"), clone=accepted.get("clone")))
    if request.exists():
        return dict(state="request written", request=pin(request))
    return dict(state="no request written")


def run_block(tag, doc, index, cap):
    body = re.findall(r"```sh\n(.*?)```", doc.read_text(), flags=re.S)[index]
    # Keep the published body verbatim. The shell function handles a concurrent
    # main update at the exact push that needs retrying, before the next line.
    retry = """git() {
  if [ "$1" != push ]; then command git "$@"; return; fi
  local attempt
  for attempt in 1 2 3 4 5; do
    if command git "$@" >"$cq1429_git_log" 2>&1; then
      cat "$cq1429_git_log"
      return 0
    fi
    cat "$cq1429_git_log" >&2
    if ! grep -q '\\[rejected\\]' "$cq1429_git_log"; then return 1; fi
    command git pull --rebase origin main || return 1
  done
  return 1
}
"""
    local = WORK / "tmp" / f"{tag}.sh"
    local.write_text(f"cq1429_git_log={WORK / 'tmp' / (tag + '.git.log')}\n" + retry + body)
    return children([(tag, ["/bin/bash", local], cap)])[tag]


def archive_failure(current, label):
    source = Path(current["clone"]) / OUTPUT
    if source.is_dir():
        OUTPUT.mkdir(parents=True, exist_ok=True)
        tag = "gate_failure_copy"
        timing = children([(tag, ["/bin/cp", "-cR", f"{source}/.", OUTPUT], 120)])[tag]
        need(timing["returncode"] == 0, "failed to archive the gate output tree")
        archive = dict(state="copied", destination=str(OUTPUT), timing=timing)
    else:
        archive = dict(state="output tree absent", source=str(source))
    log = subprocess.run(["tail", "-40", STATE / "job.log"], text=True, capture_output=True,
                         check=True, timeout=15).stdout.splitlines()
    return dict(runner_state=label, archive=archive, last_40_log_lines=log)


def check_gate(boundary):
    line = status()
    checkpoint(f"GATE_{boundary}", status=line)
    print(line, flush=True)
    prior = OUT / "GATE_HANDOFF.json"
    if prior.exists():
        row = read(prior)
        if row["fg1412"]["state"] != "accepted":
            row["fg1412"] = pending_request() | {
                key: value for key, value in row["fg1412"].items() if key in {"timing", "blocker"}
            }
            checkpoint("GATE_HANDOFF", **{key: value for key, value in row.items()
                       if key not in {"utc", "awake_seconds", "remaining_seconds", "free_bytes"}})
        return
    prefix = f"long job: {JOB} "
    if not line.startswith(prefix):
        return
    label = line.removeprefix(prefix).split(",", 1)[0]
    if label not in {"finished", "failed", "expired", "stopped"}:
        return
    if deadline() - awake() < 500:
        checkpoint("GATE_HANDOFF", status="INSUFFICIENT_TIME_FOR_HANDOFF", runner=line,
                   fg1412=pending_request())
        return
    current = read(STATE / "current.json")
    need(current["name"] == JOB, "runner moved to a different job during its status check")
    try:
        if label == "finished":
            timing = run_block("gate_grade", GATE, 1, 240)
            need(timing["returncode"] == 0, f"frozen gate handoff stopped at {timing['log']['path']}")
            grade = read(GUARD / "JOB_GRADE.json")
            gate = dict(runner_state=label, grade=grade, timing=timing,
                        r2="not evaluated by the frozen guarded R0 gate",
                        grade_commit=git_file_commit(GUARD / "JOB_GRADE.json"))
        else:
            gate = archive_failure(current, label)
    except Exception as error:
        checkpoint("GATE_HANDOFF", status="GATE_HANDOFF_BLOCKED", runner=line,
                   blocker=str(error), fg1412=pending_request())
        return
    try:
        submission = run_block("fg1412_submit", FRESH, 0, 120)
        fresh = pending_request() | {"timing": submission}
        if submission["returncode"] != 0:
            fresh["blocker"] = Path(submission["log"]["path"]).read_text()[-1800:]
    except Exception as error:
        fresh = pending_request() | {"blocker": str(error)}
    checkpoint("GATE_HANDOFF", status="COLLECTED", runner=line, gate=gate, fg1412=fresh)


def git_file_commit(path):
    return subprocess.run(["git", "log", "-1", "--format=%H", "--", path], check=True,
                          capture_output=True, text=True, timeout=15).stdout.strip()
