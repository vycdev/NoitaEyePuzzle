"""Execute the frozen FRESHGATE38 handoff after the runner has ended."""
import ctypes
from pathlib import Path
import os
import signal
import subprocess
import time

from tt1443_pins import status
from tt1443_runtime import (GIB, HARD, LIBPROC, OUT, WORK, awake, checkpoint, elapsed,
                            git, load, pin, publish, resident)

NAME = "freshgate38_1438_20261118"
ROOT = Path.home() / "eyeloop/longjob"
RESULTS = Path("results") / NAME
HANDOFF = RESULTS / "HANDOFF.md"
ACCEPTED = "df5c77403020fda7360d182b374571ce20089d7d"
SEALED = "754c57358902537b0d0f30d08d2b57c79f6aff99"
PYTHON = Path.home() / "eyeloop/venv/bin/python"
WAIT_LIMIT = 11700


def job_record():
    paths = [ROOT / "current.json", *ROOT.glob(f"history/{NAME}-*/current.json")]
    rows = [(path, load(path)) for path in paths if path.is_file()]
    return max(((path, row) for path, row in rows
                if row["name"] == NAME and row["step"] == 1438 and "clone" in row),
               key=lambda item: item[1]["accepted"])


def probe():
    text = status()
    prefix = f"long job: {NAME} "
    if text.startswith(prefix):
        return text.split()[3].rstrip(","), text
    try:
        record, _ = job_record()
        state = (record.parent / "state").read_text().strip()
    except (ValueError, FileNotFoundError):
        state = "unknown"
    return state, text


def poll(label):
    state, text = probe()
    stamp = checkpoint(label, status=state.upper(), runner=text)
    return state, stamp


def child_pids(pid):
    buffer = (ctypes.c_int * 32)()
    size = LIBPROC.proc_listchildpids(pid, buffer, ctypes.sizeof(buffer))
    return [child for child in list(buffer)[:max(0, size)] if child]


def stop_handoff(proc):
    # Let the frozen Python adapter's finally clause kill and reap its solver.
    if proc.poll() is None:
        proc.send_signal(signal.SIGINT)
        try:
            proc.wait(timeout=5)
        except subprocess.TimeoutExpired:
            os.killpg(proc.pid, signal.SIGKILL)
    proc.wait()


def run_handoff(action, args):
    from shutil import disk_usage

    free = disk_usage(WORK).free
    assert free >= 6 * GIB, f"Only {free} free bytes before {action}"
    log = WORK / "outputs" / f"gate_{action}.log"
    command = [PYTHON, "-B", "scripts/fg1438_handoff.py", action, *args]
    started = awake()
    peak = 0
    with log.open("w") as stream:
        proc = subprocess.Popen(command, stdout=stream, stderr=subprocess.STDOUT,
                                start_new_session=True, env=dict(os.environ, LONGJOB_WORKERS="1"))
        try:
            last_probe = elapsed()
            while proc.poll() is None:
                peak = max(peak, *(resident(pid) for pid in child_pids(proc.pid)), 0)
                if peak >= 4 * GIB:
                    raise RuntimeError(f"4 GiB watchdog stopped {action} at {peak} bytes")
                if elapsed() >= HARD - 30:
                    raise TimeoutError(f"Hard awake cap interrupted the gate {action}")
                if elapsed() - last_probe >= 900:
                    poll(f"A_{action.upper()}_HEARTBEAT")
                    last_probe = elapsed()
                time.sleep(0.5)
        finally:
            stop_handoff(proc)
    if proc.returncode:
        raise RuntimeError(f"Frozen {action} exited {proc.returncode}\n{log.read_text()[-5000:]}")
    return dict(seconds=awake() - started, free_bytes_before=free,
                peak_sampled_solver_rss_bytes=peak, reaped=True, log=pin(log))


def handoff():
    state, stamp = poll("A_START")
    assert state in ("finished", "failed", "expired", "stopped"), stamp
    git("fetch", "origin", "main")
    assert git("show", f"{ACCEPTED}:{HANDOFF}").stdout == HANDOFF.read_text()
    git("merge-base", "--is-ancestor", SEALED, "origin/main")
    _, job = job_record()
    assert job["step"] == 1438 and job["name"] == NAME
    stages = (
        ("collect", "JOB_SEALED_OUTPUTS.json", "Seal fresh 3/8 puzzle outputs before opening answers",
         ("--job-root", job["clone"])),
        ("replay", "WITNESS_REPLAYS.json", "Seal reconstructed fresh 3/8 cutoff witnesses", ()),
        ("grade", "JOB_GRADE.json", "Grade the sealed fresh 3/8 puzzle gate", ()),
    )
    for action, filename, message, args in stages:
        label = f"A_{action.upper()}"
        path = RESULTS / filename
        checkpoint(label + "_START", status="STARTED", runner=status())
        previous = git("show", f"origin/main:{path}", check=False)
        if path.exists() and not previous.returncode:
            assert previous.stdout == path.read_text()
            assert git("show", f"HEAD:{path}").stdout == path.read_text()
            timing = None
        else:
            if path.exists():
                # Resume publication after a transport error without repeating a completed stage.
                committed = git("show", f"HEAD:{path}", check=False)
                if not committed.returncode and committed.stdout == path.read_text():
                    while True:
                        pushed = git("push", "origin", "main", check=False)
                        if not pushed.returncode:
                            break
                        if "[rejected]" not in pushed.stderr or elapsed() >= HARD - 60:
                            raise RuntimeError(pushed.stderr)
                        git("pull", "--rebase", "origin", "main")
                    timing = None
                else:
                    raise RuntimeError(f"Existing unpublished {path} has no matching local commit")
            else:
                timing = run_handoff(action, args)
                publish(message, [path])
        assert git("show", f"origin/main:{path}").stdout == path.read_text()
        commit = git("log", "-1", "--format=%H", "origin/main", "--", path).stdout.strip()
        checkpoint(label, status="PUBLISHED", runner=status(), receipt=pin(path),
                   commit=commit, timing=timing)
    return checkpoint("PART_A", status=load(RESULTS / "JOB_GRADE.json")["status"],
                      runner=status(), cutoff_grade=pin(RESULTS / "JOB_GRADE.json"))
