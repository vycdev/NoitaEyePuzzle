"""Awake-time checkpoints and one-child supervision for the LAZY43 puzzle."""
import ctypes
from datetime import datetime, timezone
import os
from pathlib import Path
import re
import shutil
import signal
import subprocess
import time

from sc1409_replay_io import pin, read, verify, write

WORK = Path("generated/lz1435")
OUT = Path("results/lazy43_1435_20261118")
PYTHON = Path.home() / "eyeloop/venv/bin/python"
CQ = Path("results/clause43_1429_20261118")
FG = Path("results/freshgate716c_1412_20261118")
JOB = Path.home() / "eyeloop/longjob"
GIB = 1 << 30
RESERVE = 180
LIBPROC = ctypes.CDLL("/usr/lib/libproc.dylib")


def need(condition, message):
    if not condition:
        raise ValueError(message)


def awake():
    return time.clock_gettime(time.CLOCK_UPTIME_RAW)


def utc():
    return datetime.now(timezone.utc).isoformat()


def remaining():
    return read(OUT / "START.json")["start_awake"] + 14400 - awake()


def configure():
    for subdir in ("tmp", "cache", "outputs", "inputs", "stock"):
        (WORK / subdir).mkdir(parents=True, exist_ok=True)
    for var in ("TMPDIR", "TMP", "TEMP"):
        os.environ[var] = str((WORK / "tmp").resolve())
    os.environ.update(PYTHONDONTWRITEBYTECODE="1", PYTHONPATH=str(Path("scripts").resolve()),
                      XDG_CACHE_HOME=str((WORK / "cache").resolve()))
    for var in ("OPENBLAS", "OMP", "MKL", "VECLIB_MAXIMUM", "NUMEXPR", "BLIS"):
        os.environ[f"{var}_NUM_THREADS" if var != "VECLIB_MAXIMUM" else "VECLIB_MAXIMUM_THREADS"] = "1"
    ctypes.CDLL(None).pthread_set_qos_class_self_np(9, 0)


def checkpoint(name, **fields):
    row = dict(utc=utc(), remaining_seconds=remaining(), free_bytes=shutil.disk_usage(WORK).free,
               **fields)
    row["awake_seconds"] = 14400 - row["remaining_seconds"]
    write(OUT / f"{name}.json", row)
    print(name, row.get("status", ""), round(row["awake_seconds"], 2), flush=True)
    return row


def resident(pid):
    buffer = ctypes.create_string_buffer(256)
    size = LIBPROC.proc_pidinfo(pid, 4, 0, buffer, len(buffer))
    return int.from_bytes(buffer.raw[8:16], "little") if size >= 16 else 0


def group_resident(group):
    pids = (ctypes.c_int * 64)()
    size = LIBPROC.proc_listpids(2, group, pids, ctypes.sizeof(pids))
    return max((resident(pid) for pid in pids[:size // ctypes.sizeof(ctypes.c_int)] if pid), default=0)


def child(tag, command, cap, *, group=False):
    path = WORK / "outputs" / f"{tag}.timing.json"
    command = list(map(str, command))
    if path.exists():
        row = read(path)
        need(row["command"] == command and row["cap_seconds"] == cap, f"{tag}: child settings changed")
        return row
    free = shutil.disk_usage(WORK).free
    need(free >= 6 * GIB, f"{tag}: below 6 GiB free")
    need(remaining() > cap + RESERVE, f"{tag}: insufficient awake time")
    log = path.with_name(f"{tag}.log")
    start, launched = awake(), utc()
    peak, reason = 0, None
    with log.open("w") as stream:
        process = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                   start_new_session=True)
        reaped = False
        try:
            while True:
                peak = max(peak, group_resident(process.pid) if group else resident(process.pid))
                pid, status, usage = os.wait4(process.pid, os.WNOHANG)
                if pid:
                    reaped = True
                    break
                left = cap - (awake() - start)
                if peak >= 4 * GIB or left <= 0:
                    reason = "memory" if peak >= 4 * GIB else "time"
                    try:
                        os.killpg(process.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    _, status, usage = os.wait4(process.pid, 0)
                    reaped = True
                    break
                time.sleep(min(.12, left))
        finally:
            if reaped:
                process.returncode = os.waitstatus_to_exitcode(status)
            else:
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
                process.wait()
    peak = max(peak, usage.ru_maxrss)
    row = dict(tag=tag, command=command, launched_utc=launched, cap_seconds=cap,
               free_bytes_before=free, elapsed_seconds=awake() - start, peak_rss_bytes=peak,
               cpu_seconds=usage.ru_utime + usage.ru_stime, watchdog="memory" if peak >= 4 * GIB else reason,
               returncode=process.returncode, reaped=True, log=pin(log))
    write(path, row)
    return row


def git(*args, check=True):
    return subprocess.run(["git", "-c", "pack.threads=1", *args], capture_output=True, text=True,
                          timeout=50, check=check)


def publish(message, paths):
    git("add", "--", *map(str, paths))
    subprocess.run([PYTHON, "-B", "scripts/check_artifact_budget.py"], check=True, timeout=30)
    git("diff", "--cached", "--check")
    git("commit", "-m", message)
    for _ in range(12):
        result = git("push", "origin", "main", check=False)
        if result.returncode == 0:
            return git("rev-parse", "HEAD").stdout.strip()
        print(result.stderr.strip(), flush=True)
        need("[rejected]" in result.stderr, "push failed")
        git("pull", "--rebase", "origin", "main")
    raise RuntimeError("main advanced during all push attempts")


def gate(boundary):
    line = subprocess.run([Path.home() / "eyeloop/longjob_runner.sh", "status"],
                          capture_output=True, text=True, check=True, timeout=15).stdout.strip()
    tail = subprocess.run(["tail", "-40", JOB / "job.log"], capture_output=True,
                          text=True, check=True, timeout=15).stdout.splitlines()
    prefix = "long job: freshgate716c_1412_20261118 "
    label = line.removeprefix(prefix).split(",", 1)[0] if line.startswith(prefix) else "other"
    record = read(OUT / "GATE.json") if (OUT / "GATE.json").exists() else {}
    checks = record.get("checks", [])
    checks.append(dict(boundary=boundary, utc=utc(), state=label, last_lines=tail[-8:]))
    fields = dict(status=label, runner=line, checks=checks)
    if "handoff" in record:
        fields.update(handoff=record["handoff"])
    elif label in {"finished", "failed", "expired", "stopped"}:
        expected = read("results/fgsubmit_1433_20261118/SUBMISSION.json")["request"]
        current = read(JOB / "current.json")
        need(all(current[k] == expected[k] for k in ("name", "command", "step", "workers")),
             "runner record differs from fg1412 submission")
        clone = Path(current["clone"])
        acceptance = read("results/fgsubmit_1433_20261118/ACCEPTANCE.json")
        need(str(clone) == acceptance["runner_clone"], "fg1412 clone differs from acceptance")
        source = clone / acceptance["solver_collector_subroot"]
        path = FG / "generated"
        if label != "finished":
            copied = copy_gate_outputs("gate_failure_copy", source, Path.cwd(), 120)
            fields["handoff"] = dict(archive=str(path), copied=copied, last_40_log_lines=tail)
        elif (FG / "JOB_GRADE.json").exists():
            fields["handoff"] = dict(grade=pin(FG / "JOB_GRADE.json"),
                                     commit=git("log", "-1", "--format=%H", "--",
                                                str(FG / "JOB_GRADE.json")).stdout.strip())
        elif remaining() > RESERVE + 120:
            fields["handoff"] = grade_gate(clone, source)
        else:
            fields["handoff"] = dict(blocker="Insufficient awake time for frozen collection and grading.")
    return checkpoint("GATE", **fields)


def copy_gate_outputs(tag, source, dest, cap):
    outputs = FG / "generated"
    (dest / outputs).mkdir(parents=True, exist_ok=True)
    paths = [source / outputs / name for name in
             ("attempts", "PROGRESS.json", "RESULT.json", "CHECKPOINT.jsonl", "JOB_SEALED_OUTPUTS.json")]
    paths = [path for path in paths if path.exists()]
    if not paths:
        return dict(output_tree_absent=str(source / outputs))
    timing = child(tag, ["/bin/cp", "-cR", *paths, dest / outputs], cap)
    need(timing["returncode"] == 0, "fg1412 output copy failed")
    return dict(files=[path.name for path in paths], timing=timing)


def grade_gate(clone, source):
    handoff = (FG / "HANDOFF.md").read_text()
    block = re.findall(r"```sh\n(.*?)```", handoff, re.S)[1]
    need((clone / "scripts/fg1433_launch.py").is_file(), "fg1412 clone path differs")
    # Run the published block with its push retry. Check disk again before each
    # frozen Python invocation, including any replay that spawns a native solver.
    wrapper = r'''git() {
  if [ "$1" != push ]; then command git "$@"; return; fi
  local attempt
  for attempt in {1..12}; do
    if command git "$@" >"$lz_git_log" 2>&1; then cat "$lz_git_log"; return 0; fi
    cat "$lz_git_log" >&2
    if ! grep -q '\[rejected\]' "$lz_git_log"; then return 1; fi
    command git pull --rebase origin main || return 1
  done
  return 1
}
function /Users/vycdev/eyeloop/venv/bin/python {
  local free_kib
  free_kib=$(df -k . | awk 'END {print $4}')
  printf 'free_kib_before_python=%s\n' "$free_kib"
  test "$free_kib" -ge 6291456 || return 1
  command /Users/vycdev/eyeloop/venv/bin/python "$@"
}
'''

    def run_block(tag, job):
        body, changes = re.subn(r"^job=.*$", f"job={job}", block, flags=re.M)
        need(changes == 1, "fg1412 job assignment differs")
        script = WORK / "tmp" / f"{tag}.sh"
        script.write_text(f"lz_git_log={WORK / 'tmp' / 'gate_push.log'}\n" + wrapper + body)
        receipt = WORK / "outputs" / f"{tag}.timing.json"
        cap = read(receipt)["cap_seconds"] if receipt.exists() else int(remaining() - RESERVE - 2)
        return child(tag, ["/bin/bash", script], cap, group=True)

    attempts = [run_block("fg1412_handoff", source)]
    grade = FG / "JOB_GRADE.json"
    detail = {}
    error = Path(attempts[-1]["log"]["path"]).read_text()
    if attempts[-1]["returncode"] != 0 and "Expected the finished 1412 job copy" in error:
        # The published launcher writes in its launch-tree subroot. The frozen
        # collector accepts only runner-style root basenames. Stage a byte copy
        # of that output tree and keep the frozen grader and seals unchanged.
        mirror = (WORK / "tmp" / f"{clone.name}-output-copy").absolute()
        copied = copy_gate_outputs("fg1412_pristine_copy", source, mirror, 120)
        detail.update(local_output_copy=copied, recorded_root=str(source),
                      route="Frozen collector requires a runner-style basename.")
        attempts.append(run_block("fg1412_handoff_copy", mirror))
    if attempts[-1]["returncode"] != 0 or not grade.is_file():
        return dict(attempts=attempts, blocker=Path(attempts[-1]["log"]["path"]).read_text()[-1500:],
                    **detail)
    commits = {name: git("log", "-1", "--format=%H", "--", str(FG / name)).stdout.strip()
               for name in ("JOB_SEALED_OUTPUTS.json", "WITNESS_REPLAYS.json", "JOB_GRADE.json")}
    return dict(grade=pin(grade), commits=commits, attempts=attempts, **detail)


def boundary(name):
    checkpoint(name)
    need(remaining() > RESERVE, "four-hour awake cap")
    return gate(name)
