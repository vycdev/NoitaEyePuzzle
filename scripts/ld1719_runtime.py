"""One awake clock and one supervised worker for the 43-card puzzle ladder."""
import os
from pathlib import Path
import subprocess
import sys
from time import sleep

from ft1578_runtime import Child, ROOT, awake, environment, free_disk, interruptible, pin, read, utc, verify, write

OUT = ROOT / "results/ladder43_1719_20261124"
WORK = ROOT / "generated/ladder43_1719"
TMP = WORK / "ld1719_tmp"
ASSETS = WORK / "ld1719_assets"
RUNS = WORK / "ld1719_runs"
PACKETS = WORK / "ld1719_solver"
EVALUATOR = WORK / "ld1719_evaluator"
HISTORY = ROOT / "results/shuffleproof43_1710_20261123"
ARCHIVE = ROOT.with_name("NoitaEyePuzzle-lane3") / "generated/shuffleproof43_1710"
BASE = HISTORY / "FREEZE.json"
V2_DIR = ROOT / "results/handoff57_1715_20261124"
V2 = V2_DIR / "PREREGISTRATION.json"
START = OUT / "ld1719_START.json"
CLOSEOUT = 240


def setup():
    for path in (OUT, TMP, ASSETS, RUNS, PACKETS, EVALUATOR):
        path.mkdir(parents=True, exist_ok=True)
    EVALUATOR.chmod(0o700)
    environment(TMP)
    os.environ.update(GIT_TERMINAL_PROMPT="0", GIT_CONFIG_COUNT="3",
                      GIT_CONFIG_KEY_0="pack.threads", GIT_CONFIG_VALUE_0="1",
                      GIT_CONFIG_KEY_1="fetch.parallel", GIT_CONFIG_VALUE_1="1",
                      GIT_CONFIG_KEY_2="submodule.fetchJobs", GIT_CONFIG_VALUE_2="1")
    interruptible()


def hard_end():
    start = read(START)
    return start["start_awake"] + start["hard_awake_seconds"]


def checkpoint(name, **fields):
    end = hard_end()
    path = OUT / f"ld1719_{name}.json"
    now = awake()
    row = dict(utc=utc(), awake_seconds=round(now - read(START)["start_awake"], 3),
               remaining_awake_seconds=round(end - now, 3), **fields)
    write(path, row)
    print(name, row.get("status"), row["awake_seconds"], flush=True)
    return row


def stage(number, end=None):
    deadline = min(end if end is not None else hard_end(), hard_end() - CLOSEOUT)
    assert awake() < deadline, f"Awake deadline before stage {number}"
    checkpoint(f"STAGE{number}_START", status="RUNNING", deadline_awake=deadline, free_bytes=free_disk())
    return deadline


def launch(entry, args, label, cap, end):
    cap = min(cap, end - awake())
    if cap < 3:
        raise TimeoutError(f"Less than three seconds for {label}")
    if entry in ("sp1710_worker.py", "hf1715_worker.py"):
        entry = "ld1719_worker.py"
    log = TMP / f"ld1719_{label}-{int(awake()*1000)}.log"
    child = Child(entry, args, log, cap)
    try:
        while child.poll("threads" if child.peak_threads > 1 else None) is None:
            sleep(0.25)
    finally:
        if child.result is None:
            child.poll("interrupted")
        timing = child.result | dict(label=label, entry=entry, log=pin(log))
        write(log.with_suffix(".timing.json"), timing)
        print(label, timing["returncode"], timing["watchdog"], timing["awake_seconds"], flush=True)
    return timing


def at(spec):
    return ROOT / verify(spec)["path"]


def good(timing):
    return timing["returncode"] == 0 and timing["watchdog"] is None


def output(label):
    return RUNS / f"ld1719_{label}.json"


def git(*args, check=True):
    free_disk()
    cap = min(60, hard_end() - awake())
    return subprocess.run(["git", *map(str, args)], cwd=ROOT, check=check,
                          capture_output=True, timeout=cap)


def match_commit(revision, path):
    rel = path.relative_to(ROOT)
    assert git("show", f"{revision}:{rel}").stdout == path.read_bytes(), str(rel)


def publish(paths, message):
    assert not git("diff", "--cached", "--name-only").stdout
    git("add", "--", *(path.relative_to(ROOT) for path in paths))
    free_disk()
    subprocess.run([sys.executable, "-B", "scripts/check_artifact_budget.py"], cwd=ROOT,
                   check=True, timeout=min(60, hard_end() - awake()))
    staged = git("diff", "--cached", "--quiet", check=False).returncode
    assert staged in (0, 1)
    if staged == 1:
        print(git("commit", "-m", message).stdout.decode(), flush=True)
    while hard_end() - awake() > 8:
        push = git("push", "origin", "main", check=False)
        details = (push.stdout + push.stderr).decode()
        print(details, flush=True)
        if push.returncode == 0:
            return git("rev-parse", "HEAD").stdout.decode().strip()
        if not any(word in details for word in ("[rejected]", "fetch first", "non-fast-forward",
                                                "cannot lock ref")):
            raise RuntimeError(details)
        print(git("pull", "--rebase", "origin", "main").stdout.decode(), flush=True)
    raise TimeoutError("Awake deadline during Git publication")
